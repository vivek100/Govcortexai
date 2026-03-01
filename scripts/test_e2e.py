"""
End-to-End Test Suite for GovCortexAI
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from src.database.cell_repository import CellRepository
from src.models.cell import Cell
from src.models.intent import Intent
from src.models.report import ReportResult
from datetime import datetime
import hashlib


class TestCellRepository:
    """Test cell repository operations"""
    
    def test_create_and_retrieve_cell(self):
        """Test creating and retrieving a cell"""
        repo = CellRepository()
        
        # Create test cell
        code = "SELECT COUNT(*) FROM customers"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        cell_data = {
            'cell_type': 'sql',
            'name': 'test_customer_count',
            'description': 'Count all customers',
            'code': code,
            'code_hash': code_hash,
            'tags': ['customers', 'count'],
            'status': 'pending',
            'created_by': 'test_user'
        }
        
        # Create cell
        cell_id = repo.create_cell(cell_data)
        assert cell_id is not None
        
        # Retrieve cell
        retrieved = repo.get_by_id(cell_id)
        assert retrieved is not None
        assert retrieved['name'] == 'test_customer_count'
        assert retrieved['status'] == 'pending'
        
        print(f"✓ Cell created and retrieved: {cell_id}")
    
    def test_approve_cell(self):
        """Test approving a cell"""
        repo = CellRepository()
        
        # Create test cell
        code = "SELECT SUM(amount) FROM orders"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        cell_data = {
            'cell_type': 'sql',
            'name': 'test_total_revenue',
            'description': 'Total revenue',
            'code': code,
            'code_hash': code_hash,
            'tags': ['revenue'],
            'status': 'pending',
            'created_by': 'test_user'
        }
        
        cell_id = repo.create_cell(cell_data)
        
        # Approve cell
        success = repo.approve_cell(cell_id, 'data_team')
        assert success
        
        # Verify approval
        cell = repo.get_by_id(cell_id)
        assert cell['status'] == 'approved'
        assert cell['approved_by'] == 'data_team'
        
        print(f"✓ Cell approved: {cell_id}")
    
    def test_reject_cell(self):
        """Test rejecting a cell"""
        repo = CellRepository()
        
        # Create test cell
        code = "SELECT * FROM invalid_table"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        cell_data = {
            'cell_type': 'sql',
            'name': 'test_invalid_query',
            'description': 'Invalid query',
            'code': code,
            'code_hash': code_hash,
            'tags': [],
            'status': 'pending',
            'created_by': 'test_user'
        }
        
        cell_id = repo.create_cell(cell_data)
        
        # Reject cell
        success = repo.reject_cell(cell_id, 'data_team', 'Table does not exist')
        assert success
        
        # Verify rejection
        cell = repo.get_by_id(cell_id)
        assert cell['status'] == 'rejected'
        assert cell['approved_by'] == 'data_team'
        
        print(f"✓ Cell rejected: {cell_id}")
    
    def test_get_by_status(self):
        """Test filtering cells by status"""
        repo = CellRepository()
        
        pending = repo.get_by_status('pending')
        approved = repo.get_by_status('approved')
        rejected = repo.get_by_status('rejected')
        
        print(f"✓ Pending: {len(pending)}, Approved: {len(approved)}, Rejected: {len(rejected)}")
        
        assert isinstance(pending, list)
        assert isinstance(approved, list)
        assert isinstance(rejected, list)


class TestModels:
    """Test Pydantic models"""
    
    def test_intent_model(self):
        """Test Intent model validation"""
        intent = Intent(
            metric="revenue",
            dimensions=["month", "region"],
            filters={"year": 2024},
            time_range="last_month",
            raw_question="What was revenue by month and region last month?"
        )
        
        assert intent.metric == "revenue"
        assert len(intent.dimensions) == 2
        print("✓ Intent model validated")
    
    def test_cell_model(self):
        """Test Cell model validation"""
        code = "SELECT * FROM orders"
        code_hash = hashlib.sha256(code.encode()).hexdigest()
        
        cell = Cell(
            cell_id="test_123",
            cell_type="sql",
            name="test_cell",
            code=code,
            code_hash=code_hash,
            status="approved",
            approved_by="admin",
            tags=["test"],
            description="Test cell",
            created_by="system",
            created_at=datetime.now()
        )
        
        assert cell.cell_id == "test_123"
        assert cell.status == "approved"
        print("✓ Cell model validated")
    
    def test_report_model(self):
        """Test ReportResult model validation"""
        report = ReportResult(
            report_id="report_123",
            question="Test question",
            cells_used=[],
            results=[{"count": 100}],
            pending_cells=[],
            created_at=datetime.now()
        )
        
        assert report.report_id == "report_123"
        assert len(report.results) == 1
        print("✓ Report model validated")


def run_tests():
    """Run all tests"""
    print("\n" + "="*60)
    print("GovCortexAI Test Suite")
    print("="*60 + "\n")
    
    try:
        # Test models
        print("Testing Pydantic Models...")
        model_tests = TestModels()
        model_tests.test_intent_model()
        model_tests.test_cell_model()
        model_tests.test_report_model()
        print()
        
        # Test repository
        print("Testing Cell Repository...")
        repo_tests = TestCellRepository()
        repo_tests.test_create_and_retrieve_cell()
        repo_tests.test_approve_cell()
        repo_tests.test_reject_cell()
        repo_tests.test_get_by_status()
        print()
        
        print("="*60)
        print("✓ All tests passed!")
        print("="*60)
        
    except Exception as e:
        print(f"\n❌ Test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    run_tests()
