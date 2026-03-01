"""
Report Agent - Assembles final reports with provenance
"""
from crewai import Agent, Task
import os
from src.config import settings

# Set OpenAI API key for CrewAI
os.environ["OPENAI_API_KEY"] = settings.openai_api_key


def create_report_agent() -> Agent:
    """
    Create an agent that assembles complete reports
    
    Returns:
        Agent configured for report assembly
    """
    return Agent(
        role="Report Assembler",
        goal="Compile complete reports with results, provenance, and metadata",
        backstory="""You are a reporting specialist who creates comprehensive 
        business reports. You take executed results and compile them with full 
        provenance information:
        1. The original question
        2. Which approved cells were used
        3. The actual results
        4. Any pending cells waiting for approval
        5. Timestamps and metadata
        
        You create clear, well-structured reports that show exactly where each 
        number came from, ensuring full transparency and auditability.
        """,
        verbose=True,
        allow_delegation=False
    )


def assemble_report_task(agent: Agent, question: str, cells_used: str, 
                        results: str, pending_cells: str) -> Task:
    """
    Create a task for assembling the final report
    
    Args:
        agent: The report agent
        question: Original business question
        cells_used: JSON string of cells that were executed
        results: JSON string of execution results
        pending_cells: JSON string of cells pending approval
        
    Returns:
        Task configured for report assembly
    """
    return Task(
        description=f"""Assemble a complete report from these components:

Original Question: {question}

Cells Used (approved & executed):
{cells_used}

Execution Results:
{results}

Pending Cells (need approval):
{pending_cells}

Create a comprehensive JSON report with:
{{
    "question": "the original question",
    "summary": "2-3 sentence summary of findings",
    "results": [...results data...],
    "provenance": {{
        "approved_cells_used": [...list of cell objects...],
        "pending_cells": [...list of pending cell IDs...]
    }},
    "metadata": {{
        "total_cells_used": count,
        "requires_approval": boolean
    }}
}}

Make the summary human-readable and business-focused.
""",
        agent=agent,
        expected_output="Complete JSON report with all components"
    )
