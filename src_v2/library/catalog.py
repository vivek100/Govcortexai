"""Memory library catalog: Snowflake cells + notebook templates + demo examples."""
from __future__ import annotations

import hashlib
import json
import uuid
from typing import Any, Dict, List, Optional

from src.database.connection import execute_non_query, execute_query


def _normalize_tags(value: Any) -> List[str]:
    if value is None:
        return []
    if isinstance(value, list):
        return [str(v) for v in value]
    if isinstance(value, tuple):
        return [str(v) for v in value]
    as_text = str(value).strip()
    if as_text.startswith("[") and as_text.endswith("]"):
        parts = [p.strip().strip('"').strip("'") for p in as_text[1:-1].split(",") if p.strip()]
        return [p for p in parts if p]
    return [as_text] if as_text else []


def list_library_cells(
    status: str = "approved",
    cell_type: Optional[str] = None,
    limit: int = 200,
) -> List[Dict[str, Any]]:
    where = ["status = %s"]
    params: List[Any] = [status]
    if cell_type:
        where.append("cell_type = %s")
        params.append(cell_type)
    params.append(limit)

    sql = f"""
        SELECT
            cell_id, cell_type, name, description, code, tags,
            status, approved_by, approved_at, version, requested_by, created_at
        FROM bi_cells
        WHERE {' AND '.join(where)}
        ORDER BY created_at DESC
        LIMIT %s
    """
    rows = execute_query(sql, tuple(params))
    out: List[Dict[str, Any]] = []
    for row in rows:
        out.append(
            {
                "cell_id": row[0],
                "cell_type": row[1],
                "name": row[2],
                "description": row[3],
                "code": row[4],
                "tags": _normalize_tags(row[5]),
                "status": row[6],
                "approved_by": row[7],
                "approved_at": str(row[8]) if row[8] is not None else None,
                "version": row[9],
                "requested_by": row[10],
                "created_at": str(row[11]) if row[11] is not None else None,
            }
        )
    return out


def notebook_templates() -> List[Dict[str, Any]]:
    # V2 demo templates as governed memory entries.
    return [
        {
            "template_id": "nb_net_revenue_region_monthly_v1",
            "name": "Canonical Net Revenue by Region (Monthly)",
            "status": "approved",
            "version": 1,
            "description": "Canonical governed notebook workflow for monthly net revenue by region.",
            "formula_type": "net_revenue",
            "cells": [
                {
                    "cell_id": "input_01",
                    "cell_type": "input",
                    "title": "Input Parameters",
                    "inputs": ["start_date", "end_date", "regions"],
                },
                {
                    "cell_id": "sql_01",
                    "cell_type": "sql",
                    "title": "Net Revenue SQL",
                    "code": "SELECT DATE_TRUNC('month', order_date) AS month, region, SUM(amount - refund - chargeback) AS net_revenue FROM orders GROUP BY 1,2 ORDER BY 1,2",
                },
                {
                    "cell_id": "py_01",
                    "cell_type": "python",
                    "title": "MoM Prep",
                    "code": "result = preview_df.sort_values(['month', 'region'])",
                },
            ],
            "notes": "Used when memory mode is ON to enforce canonical definition.",
        },
        {
            "template_id": "nb_gross_revenue_region_monthly_v1",
            "name": "Exploratory Gross Revenue by Region (Monthly)",
            "status": "approved",
            "version": 1,
            "description": "Alternative exploratory formula template for gross revenue by region.",
            "formula_type": "gross_revenue",
            "cells": [
                {
                    "cell_id": "input_01",
                    "cell_type": "input",
                    "title": "Input Parameters",
                    "inputs": ["start_date", "end_date", "regions"],
                },
                {
                    "cell_id": "sql_01",
                    "cell_type": "sql",
                    "title": "Gross Revenue SQL",
                    "code": "SELECT DATE_TRUNC('month', order_date) AS month, region, SUM(amount) AS gross_revenue FROM orders GROUP BY 1,2 ORDER BY 1,2",
                },
            ],
            "notes": "Shown to explain ambiguity in OFF mode lane comparison.",
        },
    ]


def notebook_template_by_id(template_id: str) -> Optional[Dict[str, Any]]:
    for item in notebook_templates():
        if item["template_id"] == template_id:
            return item
    return None


def demo_examples() -> Dict[str, Any]:
    return {
        "prompts": [
            "Show monthly revenue by region for last quarter.",
            "Show monthly net revenue by region for last quarter.",
            "Show MoM net revenue growth by region.",
            "Show customer count by region and top 3 regions.",
        ],
        "snowflake_composio_usage": [
            "Use schema tools first: SHOW_TABLES / explore columns.",
            "Use guarded SQL with LIMIT and aggregations.",
            "Never dump full rows for raw tables.",
        ],
        "python_cell_patterns": [
            "Sort and format preview rows for reporting.",
            "Compute MoM growth percentages from monthly aggregates.",
            "Compute top-N region summaries for exec view.",
        ],
    }


def save_pending_cells(
    proposed_cells: List[Dict[str, Any]],
    requested_by: str = "demo_user",
) -> Dict[str, Any]:
    """
    Persist agent-generated cells as pending approval entries in bi_cells.
    """
    inserted_ids: List[str] = []
    errors: List[str] = []

    for item in proposed_cells:
        cell_id = str(item.get("cell_id") or f"proposal_{uuid.uuid4().hex[:10]}")
        cell_type = str(item.get("cell_type") or "python")
        code = str(item.get("code") or "").strip()
        if not code:
            continue
        name = str(item.get("name") or f"Proposed {cell_type.upper()} Cell")
        description = str(item.get("description") or "Agent-generated cell pending approval.")
        code_hash = hashlib.sha256(code.encode("utf-8")).hexdigest()
        tags = item.get("tags") if isinstance(item.get("tags"), list) else []
        tags = [str(tag) for tag in tags if str(tag).strip()]
        if "pending_approval" not in tags:
            tags.append("pending_approval")
        if "agent_generated" not in tags:
            tags.append("agent_generated")
        tags_json = json.dumps(tags)
        sql = """
            INSERT INTO bi_cells (
                cell_id, cell_type, name, description, code, code_hash, tags,
                status, approved_by, approved_at, version, requested_by, created_at, updated_at
            )
            SELECT
                %s, %s, %s, %s, %s, %s, TO_ARRAY(PARSE_JSON(%s)),
                %s, NULL, NULL, %s, %s, CURRENT_TIMESTAMP(), CURRENT_TIMESTAMP()
        """
        params = (
            cell_id,
            cell_type,
            name,
            description,
            code,
            code_hash,
            tags_json,
            "pending_approval",
            1,
            requested_by,
        )
        try:
            execute_non_query(sql, params)
            inserted_ids.append(cell_id)
        except Exception as exc:
            errors.append(f"{cell_id}: {exc}")

    return {
        "inserted_count": len(inserted_ids),
        "inserted_cell_ids": inserted_ids,
        "errors": errors,
    }
