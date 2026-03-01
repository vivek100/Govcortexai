"""Memory Library page for V2 demo."""
from __future__ import annotations

from typing import Any, Dict, List

import requests
import streamlit as st


API_BASE = "http://localhost:8002"

st.set_page_config(page_title="GovCortexAI V2 - Memory Library", page_icon=":books:", layout="wide")
st.title("Memory Library")
st.caption("Approved notebook memory, saved cells, and demo usage patterns.")


def _fetch(path: str, params: Dict[str, Any] | None = None) -> Dict[str, Any]:
    resp = requests.get(f"{API_BASE}{path}", params=params, timeout=30)
    resp.raise_for_status()
    return resp.json()


try:
    notebooks = _fetch("/api/v2/library/notebooks").get("items", [])
    examples = _fetch("/api/v2/library/examples")
    approved_cells = _fetch("/api/v2/library/cells", params={"status": "approved", "limit": 300}).get("items", [])
    pending_cells = _fetch("/api/v2/library/cells", params={"status": "pending_approval", "limit": 300}).get(
        "items", []
    )
except Exception as exc:
    st.error(f"Failed to load memory library: {exc}")
    st.stop()

metric_cols = st.columns(5)
metric_cols[0].metric("Notebook Templates", len(notebooks))
metric_cols[1].metric("Approved Cells", len(approved_cells))
metric_cols[2].metric("SQL Cells", len([c for c in approved_cells if c.get("cell_type") == "sql"]))
metric_cols[3].metric("Python Cells", len([c for c in approved_cells if c.get("cell_type") == "python"]))
metric_cols[4].metric("Pending Approval", len(pending_cells))

tab_nb, tab_cells, tab_pending, tab_examples = st.tabs(
    ["Notebook Memory", "Saved Cells", "Pending Approval", "Demo Playbook"]
)

with tab_nb:
    if not notebooks:
        st.info("No notebook memory templates available.")
    else:
        for nb in notebooks:
            with st.container(border=True):
                st.subheader(nb.get("name", "Unnamed Notebook"))
                st.caption(
                    f"Template ID: `{nb.get('template_id')}` | Status: `{nb.get('status')}` | "
                    f"Version: `{nb.get('version')}` | Formula: `{nb.get('formula_type')}`"
                )
                st.write(nb.get("description", ""))
                st.caption(nb.get("notes", ""))

                for cell in nb.get("cells", []):
                    cell_type = cell.get("cell_type", "cell")
                    title = cell.get("title", "Untitled")
                    with st.expander(f"{cell_type.upper()} - {title}"):
                        if cell_type == "input":
                            st.write("Inputs:", ", ".join(cell.get("inputs", [])))
                        if "code" in cell:
                            lang = "python" if cell_type == "python" else "sql"
                            st.code(cell["code"], language=lang)

with tab_cells:
    if not approved_cells:
        st.info("No approved cells found.")
    else:
        cell_type_filter = st.selectbox("Filter by type", ["all", "sql", "python", "chart"])
        q = st.text_input("Search cells by name/tag/description", "")
        filtered: List[Dict[str, Any]] = approved_cells
        if cell_type_filter != "all":
            filtered = [c for c in filtered if c.get("cell_type") == cell_type_filter]
        if q.strip():
            needle = q.lower().strip()
            filtered = [
                c
                for c in filtered
                if needle in str(c.get("name", "")).lower()
                or needle in str(c.get("description", "")).lower()
                or needle in " ".join(c.get("tags", [])).lower()
            ]

        st.caption(f"Showing {len(filtered)} cells")
        for cell in filtered:
            with st.expander(f"{cell.get('name')} ({cell.get('cell_type')})"):
                st.write(cell.get("description", ""))
                st.caption(
                    f"Cell ID: `{cell.get('cell_id')}` | Status: `{cell.get('status')}` | "
                    f"Version: `{cell.get('version')}` | Approved by: `{cell.get('approved_by')}`"
                )
                if cell.get("tags"):
                    st.write("Tags:", ", ".join(cell["tags"]))
                lang = "python" if cell.get("cell_type") == "python" else "sql"
                st.code(cell.get("code", ""), language=lang)

with tab_pending:
    if not pending_cells:
        st.info("No pending approval cells found.")
    else:
        st.caption(f"Showing {len(pending_cells)} pending cells")
        for cell in pending_cells:
            with st.expander(f"{cell.get('name')} ({cell.get('cell_type')})"):
                st.write(cell.get("description", ""))
                st.caption(
                    f"Cell ID: `{cell.get('cell_id')}` | Status: `{cell.get('status')}` | "
                    f"Version: `{cell.get('version')}` | Requested by: `{cell.get('requested_by')}`"
                )
                if cell.get("tags"):
                    st.write("Tags:", ", ".join(cell["tags"]))
                lang = "python" if cell.get("cell_type") == "python" else "sql"
                st.code(cell.get("code", ""), language=lang)

with tab_examples:
    st.subheader("Prompt Recipes")
    for prompt in examples.get("prompts", []):
        st.code(prompt, language="text")

    st.subheader("Snowflake + Composio Guidance")
    for item in examples.get("snowflake_composio_usage", []):
        st.write(f"- {item}")

    st.subheader("Python Cell Patterns")
    for item in examples.get("python_cell_patterns", []):
        st.write(f"- {item}")
