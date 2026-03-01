"""FastAPI V2 backend for dual-lane governed analytics chat."""
from __future__ import annotations

import asyncio
import json
import uuid
from typing import AsyncGenerator, List

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from src_v2.models.contracts import (
    ChatRole,
    DualTurnRequest,
    EventsResponse,
    LaneEvaluationRequest,
    LaneEvaluationResponse,
    SessionResponse,
    StreamEvent,
    TurnRequest,
    TurnResponse,
)
from src_v2.library.catalog import (
    demo_examples,
    list_library_cells,
    notebook_template_by_id,
    notebook_templates,
    save_pending_cells,
)
from src_v2.library.evaluation import classify_cells, latest_turn_events, mock_accuracy_report
from src_v2.orchestrator.react_agent import ReActAnalyticsAgent
from src_v2.orchestrator.session_store import store
from src_v2.orchestrator.tools import composio_status

load_dotenv(override=True)

app = FastAPI(
    title="GovCortexAI V2 API",
    description="Dual-lane ReAct analytics agent with governed notebook memory modes",
    version="2.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

agent = ReActAnalyticsAgent()


def _emit(event: StreamEvent) -> None:
    store.add_event(event)


@app.get("/")
def health() -> dict:
    return {"status": "healthy", "service": "GovCortexAI V2", "version": "2.0.0"}


@app.get("/api/v2/tools/status")
def tools_status() -> dict:
    return {
        "composio_snowflake": composio_status(),
        "agent_runtime": agent.status(),
    }


@app.get("/api/v2/library/cells")
def library_cells(
    status: str = Query(default="approved"),
    cell_type: str | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=1000),
) -> dict:
    try:
        items = list_library_cells(status=status, cell_type=cell_type, limit=limit)
        return {"items": items, "total": len(items)}
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to load library cells: {exc}")


@app.get("/api/v2/library/notebooks")
def library_notebooks() -> dict:
    items = notebook_templates()
    return {"items": items, "total": len(items)}


@app.get("/api/v2/library/notebooks/{template_id}")
def library_notebook(template_id: str) -> dict:
    item = notebook_template_by_id(template_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Notebook template not found")
    return item


@app.get("/api/v2/library/examples")
def library_examples() -> dict:
    return demo_examples()


@app.post("/api/v2/library/evaluate-lane", response_model=LaneEvaluationResponse)
def evaluate_lane(req: LaneEvaluationRequest) -> LaneEvaluationResponse:
    lane = store.get_events(req.session_id, req.lane_id, cursor=0)
    turn_events = latest_turn_events(lane.events)
    classified = classify_cells(turn_events)
    approved_cells = classified.get("approved_cells", [])
    proposed_cells = classified.get("proposed_cells", [])
    simulated_proposal_used = False
    if req.simulate_hybrid_if_empty and not proposed_cells and approved_cells:
        first = approved_cells[0]
        proposed_cells = [
            {
                "cell_type": first.get("cell_type", "python"),
                "name": f"Simulated Agent Proposal - {first.get('name', 'Cell')}",
                "code": str(first.get("code", "")),
                "origin": "agent:mock_from_approved",
                "status": "pending_approval",
            }
        ]
        simulated_proposal_used = True
    report = mock_accuracy_report(approved_cells, proposed_cells)

    inserted_count = 0
    inserted_cell_ids: List[str] = []
    errors: List[str] = []
    if req.persist_pending_cells and proposed_cells:
        persist_payload = []
        for idx, cell in enumerate(proposed_cells):
            persist_payload.append(
                {
                    "cell_id": f"proposal_{req.session_id}_{req.lane_id}_{idx}_{uuid.uuid4().hex[:6]}",
                    "cell_type": cell.get("cell_type", "python"),
                    "name": cell.get("name", "Proposed Cell"),
                    "description": (
                        f"Generated from session {req.session_id}, lane {req.lane_id}. "
                        "Submitted by evaluation flow."
                    ),
                    "code": cell.get("code", ""),
                    "tags": ["pending_approval", "agent_generated", req.lane_id, req.session_id],
                }
            )
        persisted = save_pending_cells(persist_payload, requested_by=req.requested_by)
        inserted_count = int(persisted.get("inserted_count", 0))
        inserted_cell_ids = list(persisted.get("inserted_cell_ids", []))
        errors = list(persisted.get("errors", []))

    return LaneEvaluationResponse(
        session_id=req.session_id,
        lane_id=req.lane_id,
        approved_cells=approved_cells,
        proposed_cells=proposed_cells,
        accuracy_score=float(report["accuracy_score"]),
        consistency=str(report["consistency"]),
        summary=str(report["summary"]),
        mix_ratio_agent=float(report["mix_ratio_agent"]),
        is_mock=bool(report.get("is_mock", True)),
        inserted_count=inserted_count,
        inserted_cell_ids=inserted_cell_ids,
        errors=errors,
        simulated_proposal_used=simulated_proposal_used,
    )


@app.post("/api/v2/chat/turn", response_model=TurnResponse)
async def chat_turn(req: TurnRequest) -> TurnResponse:
    store.ensure_lane(req.session_id, req.lane_id, req.mode)
    store.add_message(req.session_id, req.lane_id, req.mode, ChatRole.user, req.message)
    response = await asyncio.to_thread(
        agent.run_turn,
        req.session_id,
        req.lane_id,
        req.mode,
        req.message,
        _emit,
    )
    store.add_message(req.session_id, req.lane_id, req.mode, ChatRole.assistant, response.answer)
    return response


@app.post("/api/v2/chat/turns/dual", response_model=List[TurnResponse])
async def dual_turn(req: DualTurnRequest) -> List[TurnResponse]:
    left = TurnRequest(
        session_id=req.session_id,
        lane_id="left",
        mode=req.mode,
        message=req.message,
        user_id=req.user_id,
    )
    right = TurnRequest(
        session_id=req.session_id,
        lane_id="right",
        mode=req.mode,
        message=req.message,
        user_id=req.user_id,
    )

    left_task = chat_turn(left)
    right_task = chat_turn(right)
    return await asyncio.gather(left_task, right_task)


@app.get("/api/v2/chat/events/{session_id}/{lane_id}", response_model=EventsResponse)
def lane_events(session_id: str, lane_id: str, cursor: int = Query(default=0, ge=0)) -> EventsResponse:
    return store.get_events(session_id=session_id, lane_id=lane_id, cursor=cursor)


@app.get("/api/v2/chat/session/{session_id}", response_model=SessionResponse)
def session_snapshot(session_id: str) -> SessionResponse:
    snapshot = store.session_snapshot(session_id)
    if snapshot is None:
        raise HTTPException(status_code=404, detail="session not found")
    return snapshot


@app.get("/api/v2/chat/stream/{session_id}/{lane_id}")
async def lane_events_stream(
    session_id: str,
    lane_id: str,
    cursor: int = Query(default=0, ge=0),
) -> StreamingResponse:
    async def event_generator() -> AsyncGenerator[str, None]:
        local_cursor = cursor
        idle_ticks = 0
        while idle_ticks < 60:
            batch = store.get_events(session_id, lane_id, local_cursor)
            if batch.events:
                for event in batch.events:
                    payload = json.dumps(event.model_dump(mode="json"))
                    yield f"data: {payload}\n\n"
                local_cursor = batch.next_cursor
                idle_ticks = 0
            else:
                idle_ticks += 1
                yield "event: keepalive\ndata: {}\n\n"
                await asyncio.sleep(0.5)

    return StreamingResponse(event_generator(), media_type="text/event-stream")


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8002)
