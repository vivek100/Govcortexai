"""V2 contracts for dual-lane governed analytics chat."""
from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class MemoryMode(str, Enum):
    governed_memory_on = "governed_memory_on"
    governed_memory_off = "governed_memory_off"


class ChatRole(str, Enum):
    user = "user"
    assistant = "assistant"
    system = "system"


class ChatMessage(BaseModel):
    role: ChatRole
    content: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ToolAction(BaseModel):
    name: str
    input: Dict[str, Any] = Field(default_factory=dict)
    output_summary: str = ""


class TurnRequest(BaseModel):
    session_id: str
    lane_id: str = Field(description="left or right lane")
    mode: MemoryMode
    message: str
    user_id: str = "demo_user"


class DualTurnRequest(BaseModel):
    session_id: str
    mode: MemoryMode
    message: str
    user_id: str = "demo_user"


class TurnResponse(BaseModel):
    session_id: str
    lane_id: str
    mode: MemoryMode
    answer: str
    warnings: List[str] = Field(default_factory=list)
    tool_actions: List[ToolAction] = Field(default_factory=list)


class StreamEvent(BaseModel):
    event_id: int = 0
    event_type: str
    session_id: str
    lane_id: str
    mode: MemoryMode
    step: str
    message: str
    data: Dict[str, Any] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)


class LaneState(BaseModel):
    mode: MemoryMode
    messages: List[ChatMessage] = Field(default_factory=list)
    events: List[StreamEvent] = Field(default_factory=list)


class SessionState(BaseModel):
    session_id: str
    lanes: Dict[str, LaneState] = Field(default_factory=dict)
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)


class EventsResponse(BaseModel):
    session_id: str
    lane_id: str
    next_cursor: int
    events: List[StreamEvent]


class LaneSnapshot(BaseModel):
    lane_id: str
    mode: MemoryMode
    messages: List[ChatMessage]
    events_count: int


class SessionResponse(BaseModel):
    session_id: str
    lanes: List[LaneSnapshot]
    created_at: datetime
    updated_at: datetime


class LaneEvaluationRequest(BaseModel):
    session_id: str
    lane_id: str
    requested_by: str = "demo_user"
    persist_pending_cells: bool = True
    simulate_hybrid_if_empty: bool = True


class LaneEvaluationResponse(BaseModel):
    session_id: str
    lane_id: str
    approved_cells: List[Dict[str, Any]] = Field(default_factory=list)
    proposed_cells: List[Dict[str, Any]] = Field(default_factory=list)
    accuracy_score: float
    consistency: str
    summary: str
    mix_ratio_agent: float
    is_mock: bool = True
    inserted_count: int = 0
    inserted_cell_ids: List[str] = Field(default_factory=list)
    errors: List[str] = Field(default_factory=list)
    simulated_proposal_used: bool = False
