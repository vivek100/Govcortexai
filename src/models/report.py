"""
Report data model
"""
from pydantic import BaseModel, Field
from typing import List, Any, Optional
from datetime import datetime


class ReportResult(BaseModel):
    """
    Complete report with results and provenance
    """
    report_id: str = Field(..., description="Unique report identifier")
    question: str = Field(..., description="Original user question")
    cells_used: List[dict] = Field(default_factory=list, description="Cells used with metadata")
    results: Any = Field(None, description="Query results (table data)")
    pending_cells: List[str] = Field(default_factory=list, description="Cell IDs awaiting approval")
    created_at: datetime = Field(default_factory=datetime.now, description="Report creation time")
    requested_by: str = Field(default="user", description="Who requested this report")
    
    class Config:
        json_schema_extra = {
            "example": {
                "report_id": "report_abc123",
                "question": "Show me monthly net revenue",
                "cells_used": [
                    {
                        "cell_id": "cell_001",
                        "name": "net_revenue_monthly",
                        "status": "approved"
                    }
                ],
                "results": {
                    "columns": ["month", "net_revenue"],
                    "rows": [
                        ["2026-01", 125000.50],
                        ["2026-02", 138250.75]
                    ]
                },
                "pending_cells": [],
                "requested_by": "analyst@company.com"
            }
        }


class AskRequest(BaseModel):
    """Request model for asking a business question"""
    question: str = Field(..., description="Natural language business question")
    user_id: str = Field(default="default", description="User identifier")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is our monthly net revenue by region?",
                "user_id": "analyst_001"
            }
        }
