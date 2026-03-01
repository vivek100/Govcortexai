"""Streamlit V2 dual-lane comparison UI with a unified live run timeline."""
from __future__ import annotations

import time
import uuid
from typing import Dict, List

import requests
import streamlit as st


API_BASE = "http://localhost:8002"

st.set_page_config(page_title="GovCortexAI V2", page_icon=":bar_chart:", layout="wide")
st.title("GovCortexAI V2 - Dual-Lane ReAct Analytics")
st.caption("Same agent, same question, two lanes. Compare memory OFF divergence vs memory ON convergence.")

if "session_id" not in st.session_state:
    st.session_state.session_id = f"sess-{uuid.uuid4().hex[:8]}"
if "cursor_left" not in st.session_state:
    st.session_state.cursor_left = 0
if "cursor_right" not in st.session_state:
    st.session_state.cursor_right = 0
if "lane_messages" not in st.session_state:
    st.session_state.lane_messages = {"left": [], "right": []}
if "lane_events" not in st.session_state:
    st.session_state.lane_events = {"left": [], "right": []}
if "lane_eval" not in st.session_state:
    st.session_state.lane_eval = {"left": None, "right": None}


def fetch_tools_status() -> Dict:
    try:
        resp = requests.get(f"{API_BASE}/api/v2/tools/status", timeout=10)
        resp.raise_for_status()
        return resp.json()
    except Exception as exc:
        return {"error": str(exc)}


mode_label = st.radio("Memory Mode", ["Memory OFF", "Memory ON"], horizontal=True)
mode = "governed_memory_off" if mode_label == "Memory OFF" else "governed_memory_on"

status = fetch_tools_status()
if "error" in status:
    st.error(f"Backend status unavailable: {status['error']}")
else:
    composio_ready = status["composio_snowflake"]["ready"]
    llm_ready = status["agent_runtime"]["llm_task_enabled"]
    status_text = (
        f"Composio: {'ready' if composio_ready else 'not ready'} | "
        f"LLM runtime: {'ready' if llm_ready else 'not ready'}"
    )
    if composio_ready and llm_ready:
        st.success(status_text)
    else:
        st.warning(status_text)

question = st.text_area(
    "Ask an analytics question (sent to both lanes):",
    placeholder="Show monthly revenue by region for last quarter.",
    height=100,
)

examples = st.columns(4)
example_prompts = [
    "Show monthly revenue by region for last quarter.",
    "Show monthly net revenue by region for last quarter.",
    (
        "Using approved net revenue logic, show monthly net revenue by region for last quarter, "
        "then compute MoM growth per region and flag regions with >10% drop."
    ),
    "Show customer count by region.",
]
for idx, prompt in enumerate(example_prompts):
    if examples[idx].button(f"Use Example {idx + 1}", key=f"ex_{idx}"):
        question = prompt

controls = st.columns([1, 1, 4])
with controls[0]:
    send = st.button("Send to Both Lanes", type="primary", use_container_width=True)
with controls[1]:
    if st.button("New Session", use_container_width=True):
        st.session_state.session_id = f"sess-{uuid.uuid4().hex[:8]}"
        st.session_state.cursor_left = 0
        st.session_state.cursor_right = 0
        st.session_state.lane_messages = {"left": [], "right": []}
        st.session_state.lane_events = {"left": [], "right": []}
        st.session_state.lane_eval = {"left": None, "right": None}
        st.rerun()


def fetch_lane_events(lane_id: str, cursor_key: str) -> None:
    cursor = st.session_state[cursor_key]
    resp = requests.get(
        f"{API_BASE}/api/v2/chat/events/{st.session_state.session_id}/{lane_id}",
        params={"cursor": cursor},
        timeout=15,
    )
    resp.raise_for_status()
    payload = resp.json()
    events = payload.get("events", [])
    if events:
        st.session_state.lane_events[lane_id].extend(events)
    st.session_state[cursor_key] = payload.get("next_cursor", cursor)


def evaluate_lane_for_approval(lane_id: str) -> None:
    resp = requests.post(
        f"{API_BASE}/api/v2/library/evaluate-lane",
        json={
            "session_id": st.session_state.session_id,
            "lane_id": lane_id,
            "requested_by": "demo_user",
            "persist_pending_cells": True,
            "simulate_hybrid_if_empty": True,
        },
        timeout=30,
    )
    resp.raise_for_status()
    st.session_state.lane_eval[lane_id] = resp.json()


if send and question.strip():
    with st.spinner("Running both lanes..."):
        try:
            st.session_state.lane_eval = {"left": None, "right": None}
            resp = requests.post(
                f"{API_BASE}/api/v2/chat/turns/dual",
                json={
                    "session_id": st.session_state.session_id,
                    "mode": mode,
                    "message": question.strip(),
                },
                timeout=180,
            )
            resp.raise_for_status()
            answers: List[Dict] = resp.json()
            for item in answers:
                lane_id = item["lane_id"]
                st.session_state.lane_messages[lane_id].append({"role": "user", "content": question.strip()})
                st.session_state.lane_messages[lane_id].append({"role": "assistant", "content": item["answer"]})

            for _ in range(2):
                fetch_lane_events("left", "cursor_left")
                fetch_lane_events("right", "cursor_right")
                time.sleep(0.1)
        except Exception as exc:
            st.error(f"Dual-lane request failed: {exc}")

col_left, col_right = st.columns(2)


def _event_label(event: Dict) -> str:
    event_type = event.get("event_type", "event")
    step = event.get("step", "unknown")
    return f"[{event_type}] {step}"


def _render_preview(value) -> None:
    if isinstance(value, list):
        st.dataframe(value, use_container_width=True)
    elif isinstance(value, dict):
        st.json(value)
    elif value is not None:
        st.code(str(value), language="text")


def render_live_run(lane_id: str) -> None:
    st.markdown("#### Live Run Timeline")
    events = st.session_state.lane_events[lane_id][-40:]
    if not events:
        st.info("No events yet.")
        return

    for idx, event in enumerate(events):
        label = _event_label(event)
        message = event.get("message", "")
        created_at = str(event.get("created_at", ""))
        data = event.get("data", {}) if isinstance(event.get("data"), dict) else {}
        expanded = idx >= max(0, len(events) - 4)

        with st.expander(label, expanded=expanded):
            if created_at:
                st.caption(created_at)
            if message:
                st.write(message)

            step = event.get("step")
            if step == "planner":
                strategy = data.get("strategy")
                tables = data.get("available_tables")
                if tables:
                    st.caption("Available tables")
                    st.code(", ".join([str(t) for t in tables]), language="text")
                if strategy:
                    st.caption("Planner strategy")
                    st.json(strategy)
                continue

            if step in {"sql_runner", "notebook_runner"}:
                payload_input = data.get("input", {}) if isinstance(data.get("input"), dict) else {}
                sql_code = payload_input.get("sql")
                template_id = payload_input.get("template")
                if step == "notebook_runner":
                    st.caption("Status: Approved memory cell")
                else:
                    st.caption("Status: Agent-built (pending approval candidate)")
                if sql_code:
                    st.caption("SQL cell")
                    st.code(str(sql_code), language="sql")
                if template_id:
                    st.caption(f"Notebook template: `{template_id}`")
                if step == "notebook_runner" and isinstance(data.get("python_cells"), list):
                    py_cells = data.get("python_cells") or []
                    if py_cells:
                        st.caption("Notebook python cells")
                        st.json(py_cells)

                preview_rows = data.get("preview_rows")
                if preview_rows:
                    st.caption("Tool output preview")
                    _render_preview(preview_rows)
                elif data:
                    st.caption("Tool payload")
                    st.json(data)
                continue

            if step == "python_runner":
                code = data.get("input", {}).get("code") if isinstance(data.get("input"), dict) else None
                cell_meta = data.get("cell", {}) if isinstance(data.get("cell"), dict) else {}
                if cell_meta:
                    source = cell_meta.get("source", "unknown")
                    title = cell_meta.get("title", "Python Cell")
                    cell_id = cell_meta.get("cell_id", "cell")
                    st.caption(f"{title} ({source}, `{cell_id}`)")
                    if source == "notebook":
                        st.caption("Status: Approved memory cell")
                    else:
                        st.caption("Status: Agent-built (pending approval candidate)")
                if code:
                    st.caption("Python cell")
                    st.code(str(code), language="python")
                preview = data.get("preview")
                if preview is not None:
                    st.caption("Python output preview")
                    _render_preview(preview)
                elif data:
                    st.json(data)
                continue

            if step == "sql_repair":
                repaired_sql = data.get("repaired_sql")
                if repaired_sql:
                    st.caption("Repaired SQL")
                    st.code(str(repaired_sql), language="sql")
                if data.get("attempt") is not None:
                    st.caption(f"Attempt: {data.get('attempt')}")
                continue

            if data:
                st.caption("Event payload")
                st.json(data)


def render_lane(col, lane_id: str, cursor_key: str) -> None:
    with col:
        st.subheader(f"{lane_id.title()} Lane")
        st.caption(f"Session: `{st.session_state.session_id}` | Mode: `{mode}`")

        for msg in st.session_state.lane_messages[lane_id]:
            with st.chat_message("user" if msg["role"] == "user" else "assistant"):
                st.write(msg["content"])

        control_cols = st.columns(2)
        with control_cols[0]:
            if st.button(f"Refresh {lane_id.title()} Events", key=f"refresh_{lane_id}", use_container_width=True):
                fetch_lane_events(lane_id, cursor_key)
        with control_cols[1]:
            if st.button(
                f"Evaluate + Send ({lane_id.title()})",
                key=f"eval_{lane_id}",
                use_container_width=True,
            ):
                try:
                    evaluate_lane_for_approval(lane_id)
                    st.success("Evaluation complete. Agent-built cells were sent to pending approval.")
                except Exception as exc:
                    st.error(f"Evaluation failed: {exc}")
        render_live_run(lane_id)

        eval_payload = st.session_state.lane_eval.get(lane_id)
        if isinstance(eval_payload, dict):
            st.markdown("#### Evaluation")
            m1, m2, m3 = st.columns(3)
            m1.metric("Accuracy (mock)", eval_payload.get("accuracy_score"))
            m2.metric("Approved Cells", len(eval_payload.get("approved_cells", [])))
            m3.metric("Pending Cells Sent", eval_payload.get("inserted_count", 0))
            st.caption(
                f"Consistency: `{eval_payload.get('consistency')}` | "
                f"Agent Mix Ratio: `{eval_payload.get('mix_ratio_agent')}`"
            )
            st.write(eval_payload.get("summary", ""))
            with st.expander("Approved Cells Used", expanded=False):
                st.json(eval_payload.get("approved_cells", []))
            with st.expander("Proposed Cells Sent For Approval", expanded=False):
                st.json(eval_payload.get("proposed_cells", []))
            if eval_payload.get("simulated_proposal_used"):
                st.info("No planner-built cells were found; one mock proposal was generated for demo flow.")
            if eval_payload.get("errors"):
                st.warning(f"Persist errors: {eval_payload.get('errors')}")


render_lane(col_left, "left", "cursor_left")
render_lane(col_right, "right", "cursor_right")
