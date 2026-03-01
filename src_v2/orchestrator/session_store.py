"""In-memory session and lane event store for V2."""
from __future__ import annotations

from datetime import datetime
from threading import Lock
from typing import Dict, List

from src_v2.models.contracts import (
    ChatMessage,
    ChatRole,
    EventsResponse,
    LaneSnapshot,
    LaneState,
    MemoryMode,
    SessionResponse,
    SessionState,
    StreamEvent,
)


class SessionStore:
    def __init__(self) -> None:
        self._sessions: Dict[str, SessionState] = {}
        self._lock = Lock()

    def _ensure_lane_unlocked(self, session_id: str, lane_id: str, mode: MemoryMode) -> LaneState:
        session = self._sessions.get(session_id)
        if session is None:
            session = SessionState(session_id=session_id)
            self._sessions[session_id] = session

        lane = session.lanes.get(lane_id)
        if lane is None:
            lane = LaneState(mode=mode)
            session.lanes[lane_id] = lane
        else:
            lane.mode = mode
        session.updated_at = datetime.utcnow()
        return lane

    def ensure_lane(self, session_id: str, lane_id: str, mode: MemoryMode) -> LaneState:
        with self._lock:
            return self._ensure_lane_unlocked(session_id, lane_id, mode)

    def add_message(self, session_id: str, lane_id: str, mode: MemoryMode, role: ChatRole, content: str) -> None:
        lane = self.ensure_lane(session_id, lane_id, mode)
        with self._lock:
            lane.messages.append(ChatMessage(role=role, content=content))
            self._sessions[session_id].updated_at = datetime.utcnow()

    def add_event(self, event: StreamEvent) -> StreamEvent:
        with self._lock:
            lane = self._ensure_lane_unlocked(event.session_id, event.lane_id, event.mode)
            event.event_id = len(lane.events)
            lane.events.append(event)
            self._sessions[event.session_id].updated_at = datetime.utcnow()
            return event

    def get_events(self, session_id: str, lane_id: str, cursor: int = 0) -> EventsResponse:
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None or lane_id not in session.lanes:
                return EventsResponse(session_id=session_id, lane_id=lane_id, next_cursor=cursor, events=[])

            lane = session.lanes[lane_id]
            events = lane.events[cursor:]
            return EventsResponse(
                session_id=session_id,
                lane_id=lane_id,
                next_cursor=cursor + len(events),
                events=events,
            )

    def session_snapshot(self, session_id: str) -> SessionResponse | None:
        with self._lock:
            session = self._sessions.get(session_id)
            if session is None:
                return None

            lanes: List[LaneSnapshot] = []
            for lane_id, lane in session.lanes.items():
                lanes.append(
                    LaneSnapshot(
                        lane_id=lane_id,
                        mode=lane.mode,
                        messages=lane.messages,
                        events_count=len(lane.events),
                    )
                )
            return SessionResponse(
                session_id=session_id,
                lanes=lanes,
                created_at=session.created_at,
                updated_at=session.updated_at,
            )


store = SessionStore()
