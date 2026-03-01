"""
Intent data model
"""
from pydantic import BaseModel, Field
from typing import Optional, List


class Intent(BaseModel):
    """
    Structured representation of a business question
    """
    metric: str = Field(..., description="The metric being requested (e.g., 'revenue', 'customer_count')")
    dimensions: List[str] = Field(default_factory=list, description="Grouping dimensions (e.g., ['month', 'region'])")
    filters: Optional[dict] = Field(default=None, description="Optional filters as key-value pairs")
    time_range: Optional[str] = Field(default=None, description="Time range filter (e.g., 'last_6_months')")
    raw_question: str = Field(..., description="Original user question")
    
    class Config:
        json_schema_extra = {
            "example": {
                "metric": "net_revenue",
                "dimensions": ["month", "region"],
                "filters": {"region": "US_EAST"},
                "time_range": "last_6_months",
                "raw_question": "Show me monthly net revenue for US East region"
            }
        }
