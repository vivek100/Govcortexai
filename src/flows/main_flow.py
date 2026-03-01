"""
GovCortexAI Main Flow - Orchestrates the full BI pipeline
"""
from crewai.flow.flow import Flow, listen, start
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import json
import hashlib

from src.agents.intent_agent import create_intent_agent, parse_intent_task
from src.agents.cell_search_agent import create_cell_search_agent, search_cells_task
from src.agents.cell_generator_agent import create_cell_generator_agent, generate_cell_task
from src.agents.execution_agent import create_execution_agent, execute_cell_task
from src.agents.report_agent import create_report_agent, assemble_report_task
from src.database.cell_repository import CellRepository
from src.models.intent import Intent
from src.models.report import ReportResult


class BiQuestionState(BaseModel):
    """State object passed through the flow"""
    question: str
    intent: Optional[Intent] = None
    matched_cell_ids: List[str] = []
    matched_cells: List[Dict] = []
    new_cell_needed: bool = False
    generated_cell: Optional[Dict] = None
    pending_cell_ids: List[str] = []
    execution_results: List[Dict] = []
    final_report: Optional[ReportResult] = None


class GovCortexFlow(Flow[BiQuestionState]):
    """
    Main orchestration flow for governed BI questions
    
    Flow steps:
    1. Parse intent from natural language
    2. Search for matching approved cells
    3. Generate new cells if needed
    4. Execute approved cells
    5. Assemble final report with provenance
    """
    
    def __init__(self):
        super().__init__()
        self.cell_repo = CellRepository()
        
        # Initialize agents
        self.intent_agent = create_intent_agent()
        self.search_agent = create_cell_search_agent()
        self.generator_agent = create_cell_generator_agent()
        self.execution_agent = create_execution_agent()
        self.report_agent = create_report_agent()
    
    @start()
    def parse_question(self):
        """Step 1: Parse the user's question into structured intent"""
        print(f"\n=== STEP 1: Parsing question ===")
        print(f"Question: {self.state.question}")
        
        # Create and execute intent parsing task
        task = parse_intent_task(self.intent_agent, self.state.question)
        result = task.execute()
        
        # Parse the JSON result
        try:
            intent_data = json.loads(result)
            self.state.intent = Intent(**intent_data)
            print(f"Parsed intent: {self.state.intent.metric} by {self.state.intent.dimensions}")
        except Exception as e:
            print(f"Error parsing intent: {e}")
            self.state.intent = Intent(
                metric="unknown",
                dimensions=[],
                filters={},
                time_range=None,
                raw_question=self.state.question
            )
    
    @listen(parse_question)
    def search_cells(self):
        """Step 2: Search for matching approved cells"""
        print(f"\n=== STEP 2: Searching cell library ===")
        
        # Build search term from intent
        search_term = f"{self.state.intent.metric} {' '.join(self.state.intent.dimensions)}"
        print(f"Search term: {search_term}")
        
        # Create and execute search task
        intent_json = self.state.intent.model_dump_json(indent=2)
        task = search_cells_task(self.search_agent, intent_json)
        result = task.execute()
        
        # Parse result - should be list of cell IDs
        try:
            if isinstance(result, str):
                self.state.matched_cell_ids = json.loads(result)
            else:
                self.state.matched_cell_ids = result
            
            # Fetch full cell objects
            for cell_id in self.state.matched_cell_ids:
                cell = self.cell_repo.get_by_id(cell_id)
                if cell:
                    self.state.matched_cells.append(cell)
            
            print(f"Found {len(self.state.matched_cells)} matching cells")
            
            # Determine if we need a new cell
            if len(self.state.matched_cells) == 0:
                self.state.new_cell_needed = True
                print("No matches found - will generate new cell")
            
        except Exception as e:
            print(f"Error processing search results: {e}")
            self.state.new_cell_needed = True
    
    @listen(search_cells)
    def generate_if_needed(self):
        """Step 3: Generate new cell if no matches found"""
        if not self.state.new_cell_needed:
            print(f"\n=== STEP 3: Skipping generation (using existing cells) ===")
            return
        
        print(f"\n=== STEP 3: Generating new cell ===")
        
        # Create and execute generation task
        intent_json = self.state.intent.model_dump_json(indent=2)
        task = generate_cell_task(self.generator_agent, intent_json)
        result = task.execute()
        
        # Parse the generated cell
        try:
            cell_data = json.loads(result) if isinstance(result, str) else result
            
            # Calculate code hash
            code_hash = hashlib.sha256(cell_data['code'].encode()).hexdigest()
            cell_data['code_hash'] = code_hash
            
            # Create cell in database with 'pending' status
            cell_id = self.cell_repo.create_cell({
                'cell_type': cell_data['cell_type'],
                'name': cell_data['name'],
                'description': cell_data['description'],
                'code': cell_data['code'],
                'code_hash': code_hash,
                'tags': cell_data.get('tags', []),
                'status': 'pending',
                'created_by': 'system'
            })
            
            cell_data['cell_id'] = cell_id
            self.state.generated_cell = cell_data
            self.state.pending_cell_ids.append(cell_id)
            
            print(f"Generated cell: {cell_data['name']} (ID: {cell_id})")
            print(f"Status: PENDING APPROVAL")
            
        except Exception as e:
            print(f"Error generating cell: {e}")
    
    @listen(generate_if_needed)
    def execute_cells(self):
        """Step 4: Execute all approved cells"""
        print(f"\n=== STEP 4: Executing approved cells ===")
        
        # Only execute approved cells
        for cell in self.state.matched_cells:
            if cell['status'] == 'approved':
                print(f"Executing cell: {cell['name']}")
                
                try:
                    # Create and execute task
                    task = execute_cell_task(
                        self.execution_agent,
                        cell['code'],
                        cell['cell_id']
                    )
                    result = task.execute()
                    
                    # Parse results
                    result_data = json.loads(result) if isinstance(result, str) else result
                    
                    self.state.execution_results.append({
                        'cell_id': cell['cell_id'],
                        'cell_name': cell['name'],
                        'data': result_data
                    })
                    
                    print(f"✓ Executed successfully")
                    
                except Exception as e:
                    print(f"✗ Execution error: {e}")
                    self.state.execution_results.append({
                        'cell_id': cell['cell_id'],
                        'cell_name': cell['name'],
                        'error': str(e)
                    })
        
        print(f"Executed {len(self.state.execution_results)} cells")
    
    @listen(execute_cells)
    def assemble_report(self):
        """Step 5: Assemble final report with provenance"""
        print(f"\n=== STEP 5: Assembling report ===")
        
        # Prepare data for report agent
        cells_used_json = json.dumps(self.state.matched_cells, indent=2, default=str)
        results_json = json.dumps(self.state.execution_results, indent=2)
        pending_json = json.dumps(self.state.pending_cell_ids, indent=2)
        
        # Create and execute assembly task
        task = assemble_report_task(
            self.report_agent,
            self.state.question,
            cells_used_json,
            results_json,
            pending_json
        )
        result = task.execute()
        
        # Parse the final report
        try:
            report_data = json.loads(result) if isinstance(result, str) else result
            
            # Save report to database
            report_id = self.cell_repo._generate_id()
            
            from datetime import datetime
            self.state.final_report = ReportResult(
                report_id=report_id,
                question=self.state.question,
                cells_used=self.state.matched_cells,
                results=report_data.get('results', self.state.execution_results),
                pending_cells=self.state.pending_cell_ids,
                created_at=datetime.now()
            )
            
            print(f"✓ Report assembled (ID: {report_id})")
            if self.state.pending_cell_ids:
                print(f"⚠ Note: {len(self.state.pending_cell_ids)} cells pending approval")
            
        except Exception as e:
            print(f"Error assembling report: {e}")


def run_bi_question(question: str) -> BiQuestionState:
    """
    Main entry point to run a BI question through the governance flow
    
    Args:
        question: User's business intelligence question
        
    Returns:
        Final state with report and metadata
    """
    # Create flow instance
    flow = GovCortexFlow()
    
    # Run the flow - kickoff expects inputs as a dict
    final_state = flow.kickoff(inputs={"question": question})
    
    return final_state


if __name__ == "__main__":
    # Test the flow
    question = "What was our net revenue by region last month?"
    result = run_bi_question(question)
    
    print("\n" + "="*60)
    print("FINAL REPORT")
    print("="*60)
    if result.final_report:
        print(f"Question: {result.final_report.question}")
        print(f"Cells used: {len(result.final_report.cells_used)}")
        print(f"Pending approvals: {len(result.final_report.pending_cells)}")
        print(f"Results: {json.dumps(result.final_report.results, indent=2)}")
