"""Lane turn cell evaluation helpers for approval workflow."""
from __future__ import annotations

from typing import Any, Dict, List

from src_v2.library.catalog import notebook_template_by_id


def _event_dict(event: Any) -> Dict[str, Any]:
    if isinstance(event, dict):
        return event
    if hasattr(event, "model_dump"):
        return event.model_dump(mode="json")
    return {}


def latest_turn_events(events: List[Any]) -> List[Dict[str, Any]]:
    items = [_event_dict(e) for e in events]
    start_idx = -1
    for idx, item in enumerate(items):
        if item.get("event_type") == "turn_started":
            start_idx = idx
    if start_idx == -1:
        return []

    turn = items[start_idx:]
    for idx, item in enumerate(turn):
        if idx > 0 and item.get("event_type") == "turn_completed":
            return turn[: idx + 1]
    return turn


def classify_cells(turn_events: List[Dict[str, Any]]) -> Dict[str, List[Dict[str, Any]]]:
    approved: List[Dict[str, Any]] = []
    proposed: List[Dict[str, Any]] = []
    seen_keys = set()

    def add_unique(bucket: List[Dict[str, Any]], item: Dict[str, Any]) -> None:
        key = (item.get("cell_type"), item.get("code"), item.get("origin"), item.get("name"))
        if key in seen_keys:
            return
        seen_keys.add(key)
        bucket.append(item)

    for event in turn_events:
        step = str(event.get("step") or "")
        data = event.get("data") if isinstance(event.get("data"), dict) else {}

        if step == "notebook_runner":
            payload_input = data.get("input") if isinstance(data.get("input"), dict) else {}
            template_id = str(payload_input.get("template") or "").strip()
            if template_id:
                template = notebook_template_by_id(template_id) or {}
                for cell in template.get("cells", []):
                    if not isinstance(cell, dict):
                        continue
                    cell_type = str(cell.get("cell_type") or "").lower()
                    if cell_type not in {"sql", "python"}:
                        continue
                    add_unique(
                        approved,
                        {
                            "cell_type": cell_type,
                            "name": str(cell.get("title") or f"{cell_type.upper()} Notebook Cell"),
                            "code": str(cell.get("code") or ""),
                            "origin": f"notebook:{template_id}",
                            "status": "approved",
                        },
                    )

        if step == "sql_runner":
            payload_input = data.get("input") if isinstance(data.get("input"), dict) else {}
            sql = str(payload_input.get("sql") or "").strip()
            if sql:
                add_unique(
                    proposed,
                    {
                        "cell_type": "sql",
                        "name": "Agent SQL Cell",
                        "code": sql,
                        "origin": "agent:planner",
                        "status": "pending_approval",
                    },
                )

        if step == "python_runner":
            payload_input = data.get("input") if isinstance(data.get("input"), dict) else {}
            code = str(payload_input.get("code") or "").strip()
            if not code:
                continue
            cell_meta = data.get("cell") if isinstance(data.get("cell"), dict) else {}
            source = str(cell_meta.get("source") or "planner").strip().lower()
            title = str(cell_meta.get("title") or "Python Cell")
            cell_type = "python"
            if source == "notebook":
                add_unique(
                    approved,
                    {
                        "cell_type": cell_type,
                        "name": title,
                        "code": code,
                        "origin": "notebook:executed",
                        "status": "approved",
                    },
                )
            else:
                add_unique(
                    proposed,
                    {
                        "cell_type": cell_type,
                        "name": title,
                        "code": code,
                        "origin": "agent:planner",
                        "status": "pending_approval",
                    },
                )

    return {"approved_cells": approved, "proposed_cells": proposed}


def mock_accuracy_report(approved_cells: List[Dict[str, Any]], proposed_cells: List[Dict[str, Any]]) -> Dict[str, Any]:
    approved_count = len(approved_cells)
    proposed_count = len(proposed_cells)
    total = approved_count + proposed_count
    if total == 0:
        return {
            "accuracy_score": 0.5,
            "consistency": "low",
            "summary": "No executable cells found in latest turn.",
            "mix_ratio_agent": 0.0,
            "is_mock": True,
        }

    agent_ratio = proposed_count / total
    if approved_count > 0 and proposed_count > 0:
        score = 0.87
        consistency = "medium-high"
        summary = (
            f"Hybrid run detected: {approved_count} approved notebook cells and "
            f"{proposed_count} agent-built cells. Candidate cells can be sent for approval."
        )
    elif approved_count > 0:
        score = 0.93
        consistency = "high"
        summary = "All executed cells are approved notebook memory cells."
    else:
        score = 0.68
        consistency = "medium"
        summary = "Only agent-built cells were used; result is less governed."

    return {
        "accuracy_score": score,
        "consistency": consistency,
        "summary": summary,
        "mix_ratio_agent": round(agent_ratio, 2),
        "is_mock": True,
    }
