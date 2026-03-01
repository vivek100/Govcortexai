"""
FastAPI Backend for GovCortexAI
"""
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime
import asyncio

from src.flows.main_flow import run_bi_question
from src.database.cell_repository import CellRepository
from src.models.report import ReportResult

app = FastAPI(
    title="GovCortexAI API",
    description="Governed BI Agent with Human-in-the-Loop Approval",
    version="1.0.0"
)

# CORS middleware for Streamlit frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize repository
cell_repo = CellRepository()


# Request/Response Models
class QuestionRequest(BaseModel):
    question: str


class QuestionResponse(BaseModel):
    report_id: str
    question: str
    cells_used: List[dict]
    results: dict
    pending_cells: List[str]
    requires_approval: bool
    created_at: datetime


class ApprovalRequest(BaseModel):
    reviewer: str


class RejectionRequest(BaseModel):
    reviewer: str
    reason: str


class CellListResponse(BaseModel):
    cells: List[dict]
    total: int


# Health check
@app.get("/")
def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "GovCortexAI",
        "version": "1.0.0"
    }


# Question endpoints
@app.post("/api/questions", response_model=QuestionResponse)
async def ask_question(request: QuestionRequest):
    """
    Process a natural language business question
    
    Flow:
    1. Parse intent
    2. Search for approved cells
    3. Generate new cells if needed
    4. Execute approved cells
    5. Return report with results
    """
    try:
        # Run the flow asynchronously
        result = await asyncio.to_thread(run_bi_question, request.question)
        
        if not result.final_report:
            raise HTTPException(status_code=500, detail="Failed to generate report")
        
        return QuestionResponse(
            report_id=result.final_report.report_id,
            question=result.final_report.question,
            cells_used=result.final_report.cells_used,
            results=result.final_report.results,
            pending_cells=result.final_report.pending_cells,
            requires_approval=len(result.final_report.pending_cells) > 0,
            created_at=result.final_report.created_at
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing question: {str(e)}")


@app.get("/api/questions/history", response_model=List[QuestionResponse])
async def get_question_history(limit: int = 10):
    """Get recent question history"""
    # TODO: Implement report history retrieval from bi_reports table
    return []


# Cell management endpoints
@app.get("/api/cells", response_model=CellListResponse)
async def list_cells(status: Optional[str] = None, limit: int = 100):
    """
    List calculation cells
    
    Args:
        status: Filter by status (pending, approved, rejected)
        limit: Maximum number of cells to return
    """
    try:
        if status:
            cells = cell_repo.get_by_status(status)
        else:
            # Get all cells (TODO: implement get_all method)
            pending = cell_repo.get_by_status('pending')
            approved = cell_repo.get_by_status('approved')
            rejected = cell_repo.get_by_status('rejected')
            cells = pending + approved + rejected
        
        # Apply limit
        cells = cells[:limit]
        
        return CellListResponse(
            cells=cells,
            total=len(cells)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error listing cells: {str(e)}")


@app.get("/api/cells/pending", response_model=CellListResponse)
async def get_pending_cells():
    """Get all cells pending approval"""
    try:
        cells = cell_repo.get_by_status('pending')
        return CellListResponse(
            cells=cells,
            total=len(cells)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching pending cells: {str(e)}")


@app.get("/api/cells/approved", response_model=CellListResponse)
async def get_approved_cells():
    """Get all approved cells"""
    try:
        cells = cell_repo.get_by_status('approved')
        return CellListResponse(
            cells=cells,
            total=len(cells)
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching approved cells: {str(e)}")


@app.get("/api/cells/{cell_id}")
async def get_cell(cell_id: str):
    """Get a specific cell by ID"""
    try:
        cell = cell_repo.get_by_id(cell_id)
        if not cell:
            raise HTTPException(status_code=404, detail="Cell not found")
        return cell
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching cell: {str(e)}")


# Approval endpoints
@app.post("/api/cells/{cell_id}/approve")
async def approve_cell(cell_id: str, request: ApprovalRequest):
    """
    Approve a pending calculation cell
    
    This makes the cell available in the approved library for future use.
    """
    try:
        # Get the cell first to check it exists
        cell = cell_repo.get_by_id(cell_id)
        if not cell:
            raise HTTPException(status_code=404, detail="Cell not found")
        
        if cell['status'] != 'pending':
            raise HTTPException(
                status_code=400,
                detail=f"Cell is not pending (current status: {cell['status']})"
            )
        
        # Approve the cell
        success = cell_repo.approve_cell(cell_id, request.reviewer)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to approve cell")
        
        return {
            "message": "Cell approved successfully",
            "cell_id": cell_id,
            "approved_by": request.reviewer,
            "approved_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error approving cell: {str(e)}")


@app.post("/api/cells/{cell_id}/reject")
async def reject_cell(cell_id: str, request: RejectionRequest):
    """
    Reject a pending calculation cell
    
    Requires a reason for audit trail.
    """
    try:
        # Get the cell first to check it exists
        cell = cell_repo.get_by_id(cell_id)
        if not cell:
            raise HTTPException(status_code=404, detail="Cell not found")
        
        if cell['status'] != 'pending':
            raise HTTPException(
                status_code=400,
                detail=f"Cell is not pending (current status: {cell['status']})"
            )
        
        # Reject the cell
        success = cell_repo.reject_cell(cell_id, request.reviewer, request.reason)
        
        if not success:
            raise HTTPException(status_code=500, detail="Failed to reject cell")
        
        return {
            "message": "Cell rejected successfully",
            "cell_id": cell_id,
            "rejected_by": request.reviewer,
            "reason": request.reason,
            "rejected_at": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error rejecting cell: {str(e)}")


# Statistics endpoints
@app.get("/api/stats")
async def get_statistics():
    """Get system statistics"""
    try:
        pending = cell_repo.get_by_status('pending')
        approved = cell_repo.get_by_status('approved')
        rejected = cell_repo.get_by_status('rejected')
        
        return {
            "cells": {
                "total": len(pending) + len(approved) + len(rejected),
                "pending": len(pending),
                "approved": len(approved),
                "rejected": len(rejected)
            },
            "reports": {
                "total": 0  # TODO: Implement report counting
            }
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching statistics: {str(e)}")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
