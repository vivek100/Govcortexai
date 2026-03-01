"""V2 analytics tools with Composio Snowflake wiring and safety guardrails."""
from __future__ import annotations

import os
import re
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

try:
    import pandas as pd
except Exception:  # pragma: no cover - runtime optional
    pd = None

from src_v2.models.contracts import MemoryMode, ToolAction

load_dotenv(override=True)


MAX_PREVIEW_ROWS = 25
SNOWFLAKE_TOOLKITS = ["SNOWFLAKE", "SNOWFLAKE_BASIC"]


def _extract_rows(payload: Any) -> List[Dict[str, Any]]:
    """Best-effort extraction of tabular rows from tool responses."""
    if payload is None:
        return []
    if isinstance(payload, list):
        if payload and isinstance(payload[0], dict):
            return payload
        return [{"value": str(item)} for item in payload]
    if isinstance(payload, dict):
        for key in ("rows", "data", "result", "results", "output", "records"):
            value = payload.get(key)
            if isinstance(value, list):
                return _extract_rows(value)
            if isinstance(value, dict):
                nested = _extract_rows(value)
                if nested:
                    return nested
        return [payload]
    return [{"value": str(payload)}]


class ComposioSnowflakeEngine:
    """Query engine that prefers Composio Snowflake tools and falls back cleanly."""

    def __init__(self) -> None:
        self.ready = False
        self.reason = "not initialized"
        self._client = None
        self._tools: List[Any] = []
        self._connected_account_id: Optional[str] = None
        self._connected_user_id: Optional[str] = None
        self._connected_toolkit_slug: Optional[str] = None
        self._tool_versions: Dict[str, str] = {}
        self._init()

    def _init(self) -> None:
        api_key = os.getenv("COMPOSIO_API_KEY", "").strip()
        if not api_key:
            self.reason = "COMPOSIO_API_KEY is not set."
            return

        try:
            from composio import Composio  # type: ignore
        except Exception as exc:  # pragma: no cover - runtime dependency
            self.reason = f"composio import failed: {exc}"
            return

        try:
            self._client = Composio(api_key=api_key)

            # New SDK surface: fetch toolkit tools by slug.
            self._tools = self._client.tools.get_raw_composio_tools(toolkits=SNOWFLAKE_TOOLKITS)
            if not self._tools:
                self.reason = f"No Snowflake tools returned by Composio for toolkits {SNOWFLAKE_TOOLKITS}."
                self.ready = False
                return

            self._tool_versions = {
                getattr(t, "slug", ""): getattr(t, "version", None) for t in self._tools
            }

            accounts = self._client.connected_accounts.list(toolkit_slugs=SNOWFLAKE_TOOLKITS)
            active = [a for a in accounts.items if getattr(a, "status", None) == "ACTIVE"]
            selected = active[0] if active else (accounts.items[0] if accounts.items else None)
            if selected is None:
                self.reason = (
                    "No Snowflake connected account found in Composio. "
                    "Create/connect one in https://platform.composio.dev and ensure status ACTIVE."
                )
                self.ready = False
                return

            self._connected_account_id = getattr(selected, "id", None)
            if not self._connected_account_id:
                self.reason = "Connected account found but missing id."
                self.ready = False
                return
            self._connected_user_id = getattr(selected, "user_id", None)
            if not self._connected_user_id:
                self.reason = "Connected account found but missing user_id."
                self.ready = False
                return
            toolkit_obj = getattr(selected, "toolkit", None)
            self._connected_toolkit_slug = getattr(toolkit_obj, "slug", None)

            self.ready = True
            self.reason = "ready"
        except Exception as exc:  # pragma: no cover
            self.reason = f"Composio initialization failed: {exc}"
            self.ready = False

    def _tool_slug(self, tool: Any) -> str:
        for attr in ("slug", "name", "tool_name"):
            value = getattr(tool, attr, None)
            if isinstance(value, str) and value:
                return value
        return str(tool)

    def _pick_sql_tool_slug(self) -> Optional[str]:
        slugs = {self._tool_slug(t): t for t in self._tools}
        if (self._connected_toolkit_slug or "").lower() == "snowflake_basic":
            for preferred in ("SNOWFLAKE_BASIC_RUN_QUERY", "SNOWFLAKE_BASIC_SHOW_TABLES"):
                if preferred in slugs:
                    return preferred
        for preferred in ("SNOWFLAKE_EXECUTE_SQL", "SNOWFLAKE_SUBMIT_SQL_STATEMENT", "SNOWFLAKE_RUN_QUERY"):
            if preferred in slugs:
                return preferred
        for preferred in ("SNOWFLAKE_BASIC_RUN_QUERY",):
            if preferred in slugs:
                return preferred
        return next(iter(slugs.keys()), None)

    def _exec_sql(self, sql_slug: str, statement: str) -> Any:
        if self._client is None:
            raise RuntimeError("Composio client not initialized.")
        if not self._connected_account_id:
            raise RuntimeError("No connected account id available for Snowflake tool execution.")
        version = self._tool_versions.get(sql_slug)
        args: Dict[str, Any]
        if sql_slug == "SNOWFLAKE_BASIC_RUN_QUERY":
            args = {
                "query": statement,
                "database": os.getenv("SNOWFLAKE_DATABASE", "GOVCORTEX"),
                "schema_name": os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC"),
            }
        else:
            args = {"statement": statement}

        kwargs: Dict[str, Any] = {
            "slug": sql_slug,
            "arguments": args,
            "connected_account_id": self._connected_account_id,
            "user_id": self._connected_user_id,
            "dangerously_skip_version_check": True,
        }
        if version:
            kwargs["version"] = version
        return self._client.tools.execute(**kwargs)

    def run_query(self, sql: str) -> List[Dict[str, Any]]:
        if not self.ready:
            raise RuntimeError(self.reason)

        slug = self._pick_sql_tool_slug()
        if slug is None:
            raise RuntimeError("No SQL-capable Composio Snowflake tool found.")

        raw = self._exec_sql(slug, sql)
        payload = raw.model_dump() if hasattr(raw, "model_dump") else raw
        if isinstance(payload, dict) and payload.get("successful") is False:
            raise RuntimeError(str(payload.get("error") or payload.get("message") or "Composio Snowflake query failed."))
        rows = _extract_rows(payload)

        # Convert matrix rows + metadata into row dicts when available.
        if isinstance(payload, dict):
            data_obj = payload.get("data") if isinstance(payload.get("data"), dict) else {}
            matrix = data_obj.get("data")
            meta = data_obj.get("resultSetMetaData") if isinstance(data_obj, dict) else None
            row_type = meta.get("rowType") if isinstance(meta, dict) else None
            if isinstance(matrix, list) and matrix and isinstance(matrix[0], list) and isinstance(row_type, list):
                names = []
                for col in row_type:
                    if isinstance(col, dict):
                        names.append(col.get("name"))
                    else:
                        names.append(None)
                if all(isinstance(n, str) and n for n in names):
                    out: List[Dict[str, Any]] = []
                    for row in matrix:
                        out.append({names[i]: row[i] if i < len(row) else None for i in range(len(names))})
                    return out
        return rows


_engine = ComposioSnowflakeEngine()


def composio_status() -> Dict[str, Any]:
    return {
        "ready": _engine.ready,
        "reason": _engine.reason,
        "connected_account_id": _engine._connected_account_id,
        "connected_user_id": _engine._connected_user_id,
        "connected_toolkit_slug": _engine._connected_toolkit_slug,
        "tool_count": len(_engine._tools),
        "toolkits_tried": SNOWFLAKE_TOOLKITS,
    }


def _safe_sql(sql: str) -> str:
    lowered = sql.strip().lower()
    if "select *" in lowered:
        raise ValueError("Unsafe query blocked: SELECT * is not allowed.")
    if re.search(r"\b(delete|update|insert|merge|drop|truncate|alter)\b", lowered):
        raise ValueError("Unsafe query blocked: only read-only analytics SQL is allowed.")
    if " limit " not in lowered:
        sql = f"{sql.rstrip(';')} LIMIT {MAX_PREVIEW_ROWS}"
    return sql


def schema_explorer(query: str) -> ToolAction:
    db = os.getenv("SNOWFLAKE_DATABASE", "GOVCORTEX")
    schema = os.getenv("SNOWFLAKE_SCHEMA", "PUBLIC")
    sql = (
        "SELECT table_name FROM INFORMATION_SCHEMA.TABLES "
        f"WHERE table_schema = '{schema.upper()}' "
        "ORDER BY table_name "
        f"LIMIT {MAX_PREVIEW_ROWS}"
    )
    if not _engine.ready:
        raise RuntimeError(f"Composio Snowflake engine not ready: {_engine.reason}")
    rows = _engine.run_query(sql)
    table_names = [str(r.get("TABLE_NAME") or r.get("table_name") or r.get("name")) for r in rows]
    table_names = [t for t in table_names if t and t != "None"]
    summary = f"Schema exploration completed in {db}.{schema}. Tables: {', '.join(table_names[:8]) or 'none'}."
    return ToolAction(
        name="schema_explorer",
        input={"question": query, "database": db, "schema": schema},
        output_summary=summary,
    )


def sql_runner(sql: str) -> tuple[ToolAction, List[Dict[str, Any]]]:
    safe_sql = _safe_sql(sql)
    if not _engine.ready:
        raise RuntimeError(f"Composio Snowflake engine not ready: {_engine.reason}")
    rows = _engine.run_query(safe_sql)
    rows = rows[:MAX_PREVIEW_ROWS]
    summary = f"Executed guarded SQL via Composio Snowflake with {len(rows)} preview rows."

    action = ToolAction(
        name="sql_runner",
        input={"sql": safe_sql},
        output_summary=summary,
    )
    return action, rows


def notebook_runner(mode: MemoryMode, notebook_name: str, inputs: Dict[str, Any]) -> tuple[ToolAction, List[Dict[str, Any]]]:
    if mode == MemoryMode.governed_memory_off:
        raise PermissionError("Notebook memory is disabled in governed_memory_off mode.")

    canonical_sql = (
        "SELECT DATE_TRUNC('month', order_date) AS month, region, "
        "SUM(amount - refund - chargeback) AS canonical_net_revenue "
        "FROM orders GROUP BY 1,2 ORDER BY 1,2 "
        f"LIMIT {MAX_PREVIEW_ROWS}"
    )
    if not _engine.ready:
        raise RuntimeError(f"Composio Snowflake engine not ready: {_engine.reason}")
    rows = _engine.run_query(canonical_sql)
    rows = rows[:MAX_PREVIEW_ROWS]
    summary = (
        f"Executed approved notebook template '{notebook_name}' via Composio Snowflake "
        f"with {len(rows)} preview rows."
    )

    action = ToolAction(
        name="notebook_runner",
        input={"template": notebook_name, "inputs": inputs},
        output_summary=summary,
    )
    return action, rows


def python_runner(code: str, rows: List[Dict[str, Any]]) -> tuple[ToolAction, Any]:
    if pd is None:
        output = {"note": "pandas unavailable; returning raw preview rows", "rows": rows}
        action = ToolAction(
            name="python_runner",
            input={"code": code},
            output_summary="Skipped python execution because pandas is unavailable.",
        )
        return action, output

    preview_df = pd.DataFrame(rows)
    if len(preview_df.columns) > 0:
        # Snowflake often returns uppercase column names; normalize for notebook python cell portability.
        preview_df.columns = [str(col).lower() for col in preview_df.columns]
    local_ctx: Dict[str, Any] = {
        "pd": pd,
        "preview_df": preview_df,
        # Compatibility aliases for planner-generated snippets.
        "query_result": rows,
        "rows": rows,
        "result": None,
    }
    safe_builtins = {
        "__import__": __import__,
        "len": len,
        "sum": sum,
        "min": min,
        "max": max,
        "abs": abs,
        "round": round,
        "sorted": sorted,
        "range": range,
        "enumerate": enumerate,
        "list": list,
        "dict": dict,
        "set": set,
        "tuple": tuple,
    }
    exec(code, {"__builtins__": safe_builtins}, local_ctx)
    result = local_ctx.get("result")
    if hasattr(result, "to_dict"):
        result = result.to_dict(orient="records")

    action = ToolAction(
        name="python_runner",
        input={"code": code},
        output_summary="Executed python transform over preview dataset.",
    )
    return action, result
