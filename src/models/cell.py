"""
Cell data model
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class Cell(BaseModel):
    """
    Calculation cell with versioning and approval tracking
    """
    cell_id: str = Field(..., description="Unique cell identifier")
    cell_type: str = Field(..., description="Type of cell: 'sql', 'python', or 'chart'")
    name: str = Field(..., description="Human-readable name")
    description: Optional[str] = Field(None, description="What this cell calculates")
    code: str = Field(..., description="The actual SQL or Python code")
    code_hash: str = Field(..., description="SHA256 hash of code for change detection")
    status: str = Field(default="pending", description="'pending', 'approved', or 'rejected'")
    approved_by: Optional[str] = Field(None, description="Reviewer who approved/rejected")
    approved_at: Optional[datetime] = Field(None, description="When approval happened")
    version: int = Field(default=1, description="Version number")
    tags: List[str] = Field(default_factory=list, description="Searchable tags")
    requested_by: str = Field(..., description="Who requested this cell")
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
    parent_id: Optional[str] = Field(None, description="Previous version cell_id")
    comments: Optional[str] = Field(None, description="Reviewer notes")
    
    class Config:
        json_schema_extra = {
            "example": {
                "cell_id": "cell_001",
                "cell_type": "sql",
                "name": "net_revenue_monthly",
                "description": "Net revenue after refunds by month",
                "code": "SELECT DATE_TRUNC('month', order_date) AS month, SUM(amount - refund) AS net_revenue FROM orders GROUP BY 1",
                "code_hash": "a1b2c3d4e5f6...",
                "status": "approved",
                "approved_by": "data-team@company.com",
                "version": 1,
                "tags": ["revenue", "monthly", "finance"],
                "requested_by": "analyst@company.com"
            }
        }


class CellCreate(BaseModel):
    """Request model for creating a new cell"""
    cell_id: str
    cell_type: str
    name: str
    description: Optional[str] = None
    code: str
    tags: List[str] = Field(default_factory=list)
    requested_by: str = "system"


class CellApproval(BaseModel):
    """Request model for approving/rejecting a cell"""
    reviewer: str
    comments: Optional[str] = None
