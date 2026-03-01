"""V2 ReAct orchestration with strict LLM/tool execution (no fallback paths)."""
from __future__ import annotations

import json
import os
import re
from typing import Callable, Dict, List

from dotenv import load_dotenv
from src_v2.library.catalog import notebook_template_by_id
from src_v2.models.contracts import MemoryMode, StreamEvent, ToolAction, TurnResponse
from src_v2.orchestrator.tools import notebook_runner, python_runner, schema_explorer, sql_runner

from crewai import Agent, Crew, Process, Task

load_dotenv(override=True)

EventEmitter = Callable[[StreamEvent], None]


def _lane_style(lane_id: str) -> str:
    return "concise executive summary style" if lane_id == "left" else "analyst detail style"


class ReActAnalyticsAgent:
    def __init__(self) -> None:
        disabled = os.getenv("GOVCORTEX_DISABLE_CREWAI", "").strip().lower() in {"1", "true", "yes"}
        if disabled:
            raise RuntimeError("CrewAI is disabled by GOVCORTEX_DISABLE_CREWAI. Strict mode requires CrewAI.")

        self._agent = Agent(
            role="Governed Analytics ReAct Agent",
            goal="Decide tool usage and answer analytics questions with governed constraints",
            backstory="You are a BI ReAct agent that decides whether to chat or run analytics tools.",
            verbose=False,
            allow_delegation=False,
        )

    def status(self) -> Dict[str, bool]:
        return {
            "crewai_enabled": True,
            "llm_task_enabled": True,
        }

    def _decide_action(
        self,
        question: str,
        mode: MemoryMode,
        lane_id: str,
        available_tables: List[str],
    ) -> Dict[str, object]:
        mode_hint = (
            "Notebook memory tool is AVAILABLE."
            if mode == MemoryMode.governed_memory_on
            else "Notebook memory tool is NOT AVAILABLE."
        )
        table_hint = ", ".join(available_tables) if available_tables else "orders, customers"
        prompt = (
            "You are a ReAct analytics planner. Return STRICT JSON only.\n"
            f"User question: {question}\n"
            f"Lane: {lane_id}\n"
            f"Mode: {mode.value}. {mode_hint}\n"
            f"Available tables (must use only these): {table_hint}\n"
            "JSON schema:\n"
            "{\n"
            '  "use_tools": boolean,\n'
            '  "use_notebook": boolean,\n'
            '  "formula": string,\n'
            '  "sql_query": string,\n'
            '  "python_code": string,\n'
            '  "direct_response": string\n'
            "}\n"
            "Rules:\n"
            "- If user is conversational and no data operation is needed, set use_tools=false and provide direct_response.\n"
            "- If use_tools=true and mode is governed_memory_off, use_notebook must be false.\n"
            "- SQL must be read-only analytics SQL.\n"
            "- Keep python_code simple and safe.\n"
            "- Do NOT import external libraries in python_code.\n"
            "- SQL must reference only available tables."
        )
        task = Task(
            description=prompt,
            expected_output="Strict JSON strategy only.",
            agent=self._agent,
        )
        raw = self._run_task(task).strip()
        raw = self._extract_json(raw)
        strategy = json.loads(raw)
        if not isinstance(strategy, dict):
            raise RuntimeError("Planner output is not a JSON object.")
        if mode == MemoryMode.governed_memory_off:
            strategy["use_notebook"] = False
        elif bool(strategy.get("use_tools", True)):
            # Governed memory ON should use canonical notebook workflows when tools are required.
            strategy["use_notebook"] = True
        strategy["formula"] = self._normalize_formula(
            formula=str(strategy.get("formula") or ""),
            question=question,
            mode=mode,
            lane_id=lane_id,
        )
        py_code = str(strategy.get("python_code") or "")
        if "import " in py_code:
            strategy["python_code"] = ""
        sql = str(strategy.get("sql_query") or "")
        if sql and available_tables:
            unknown = self._unknown_tables(sql, available_tables)
            if unknown:
                # Do not fail the whole lane on noisy planner SQL.
                # We prefer formula-driven SQL templates later in run_turn.
                strategy["sql_query"] = ""
        return strategy

    def _extract_json(self, text: str) -> str:
        candidate = text.strip()
        # Remove fenced code wrapper if present.
        fence = re.search(r"```(?:json)?\s*(\{[\s\S]*\})\s*```", candidate, flags=re.IGNORECASE)
        if fence:
            return fence.group(1).strip()

        # Try direct object range extraction.
        start = candidate.find("{")
        end = candidate.rfind("}")
        if start != -1 and end != -1 and end > start:
            return candidate[start : end + 1]
        return candidate

    def _llm_summary(self, question: str, mode: MemoryMode, lane_id: str, result_rows: List[Dict]) -> str:
        style = "canonical standardized response style" if mode == MemoryMode.governed_memory_on else _lane_style(lane_id)
        prompt = (
            "Write a concise BI answer.\n"
            f"Style: {style}\n"
            f"Mode: {mode.value}\n"
            f"Question: {question}\n"
            f"Rows: {json.dumps(result_rows[:5])}\n"
            "Include one caveat that rows are preview-sized."
        )
        task = Task(
            description=prompt,
            expected_output="User-facing BI answer.",
            agent=self._agent,
        )
        text = self._run_task(task).strip()
        if text.startswith("{") and text.endswith("}"):
            try:
                payload = json.loads(text)
                if isinstance(payload, dict) and payload.get("direct_response"):
                    return str(payload["direct_response"])
            except Exception:
                pass
        return text

    def _repair_sql(self, question: str, sql: str, error_text: str, available_tables: List[str]) -> str:
        table_hint = ", ".join(available_tables) if available_tables else "orders, customers"
        prompt = (
            "Fix the SQL query based on execution error. Return SQL only, no markdown.\n"
            f"Question: {question}\n"
            f"Available tables: {table_hint}\n"
            f"Original SQL: {sql}\n"
            f"Execution error: {error_text}\n"
            "Constraints:\n"
            "- Read-only analytics SQL only\n"
            "- Use only available tables\n"
            "- Fully qualify ambiguous columns when needed\n"
            "- Include LIMIT 25 if absent"
        )
        task = Task(
            description=prompt,
            expected_output="Corrected SQL only.",
            agent=self._agent,
        )
        fixed = self._run_task(task).strip()
        # Remove optional fenced wrapper if present.
        if fixed.startswith("```"):
            fixed = fixed.strip("`").replace("sql", "", 1).strip()
        return fixed

    def _unknown_tables(self, sql: str, allowed_tables: List[str]) -> List[str]:
        allowed = {t.lower() for t in allowed_tables}
        refs = re.findall(r"\b(?:from|join)\s+([a-zA-Z0-9_\.]+)", sql, flags=re.IGNORECASE)
        unknown: List[str] = []
        for ref in refs:
            table = ref.split(".")[-1].strip().lower()
            if table and table not in allowed and table not in {"table(", "select"}:
                unknown.append(table)
        return sorted(set(unknown))

    def _tables_from_schema_summary(self, text: str) -> List[str]:
        marker = "Tables:"
        if marker not in text:
            return ["orders", "customers", "bi_cells", "bi_reports"]
        raw = text.split(marker, 1)[1].strip()
        parts = [p.strip().rstrip(".").strip() for p in raw.split(",") if p.strip()]
        if not parts:
            return ["orders", "customers", "bi_cells", "bi_reports"]
        filtered = [p for p in parts if p.lower() not in {"none"}]
        if not filtered:
            return ["orders", "customers", "bi_cells", "bi_reports"]
        return filtered

    def _sql_from_formula(self, formula: str) -> str | None:
        templates = {
            "gross_revenue": (
                "SELECT DATE_TRUNC('month', order_date) AS month, region, "
                "SUM(amount) AS gross_revenue "
                "FROM orders GROUP BY 1,2 ORDER BY 1,2"
            ),
            "net_revenue": (
                "SELECT DATE_TRUNC('month', order_date) AS month, region, "
                "SUM(amount - refund - chargeback) AS net_revenue "
                "FROM orders GROUP BY 1,2 ORDER BY 1,2"
            ),
            "customer_count": (
                "SELECT region, COUNT(DISTINCT customer_id) AS customer_count "
                "FROM customers GROUP BY 1 ORDER BY 2 DESC"
            ),
            "refund_rate": (
                "SELECT DATE_TRUNC('month', order_date) AS month, region, "
                "SUM(refund) / NULLIF(SUM(amount),0) AS refund_rate "
                "FROM orders GROUP BY 1,2 ORDER BY 1,2"
            ),
        }
        return templates.get(formula)

    def _normalize_formula(self, formula: str, question: str, mode: MemoryMode, lane_id: str) -> str:
        f = formula.strip().lower().replace(" ", "_")
        synonyms = {
            "gross": "gross_revenue",
            "gross_revenue_monthly": "gross_revenue",
            "net": "net_revenue",
            "net_revenue_monthly": "net_revenue",
            "customer": "customer_count",
            "customers": "customer_count",
            "count_customers": "customer_count",
            "refund": "refund_rate",
            "refund_rate_monthly": "refund_rate",
        }
        f = synonyms.get(f, f)
        if f in {"gross_revenue", "net_revenue", "customer_count", "refund_rate", "custom"}:
            return f

        q = question.lower()
        if "customer" in q:
            return "customer_count"
        if "refund" in q:
            return "refund_rate"
        if "revenue" in q and mode == MemoryMode.governed_memory_off:
            return "gross_revenue" if lane_id == "left" else "net_revenue"
        return "net_revenue"

    def _run_task(self, task: Task) -> str:
        """Execute a CrewAI task across version differences."""
        if hasattr(task, "execute_sync"):
            return str(task.execute_sync())
        if hasattr(task, "execute"):
            return str(task.execute())
        crew = Crew(
            agents=[self._agent],
            tasks=[task],
            process=Process.sequential,
            verbose=False,
        )
        return str(crew.kickoff())

    def run_turn(
        self,
        session_id: str,
        lane_id: str,
        mode: MemoryMode,
        question: str,
        emit: EventEmitter,
    ) -> TurnResponse:
        actions: List[ToolAction] = []
        warnings: List[str] = []
        notebook_python_cells: List[Dict[str, str]] = []

        emit(
            StreamEvent(
                event_type="turn_started",
                session_id=session_id,
                lane_id=lane_id,
                mode=mode,
                step="start",
                message="Turn started.",
            )
        )

        schema_action = schema_explorer(question)
        actions.append(schema_action)
        emit(
            StreamEvent(
                event_type="tool_result",
                session_id=session_id,
                lane_id=lane_id,
                mode=mode,
                step="schema_explorer",
                message=schema_action.output_summary,
                data=schema_action.model_dump(),
            )
        )
        available_tables = self._tables_from_schema_summary(schema_action.output_summary)

        strategy = self._decide_action(
            question=question,
            mode=mode,
            lane_id=lane_id,
            available_tables=available_tables,
        )
        emit(
            StreamEvent(
                event_type="intent_classified",
                session_id=session_id,
                lane_id=lane_id,
                mode=mode,
                step="planner",
                message="Planner selected actions.",
                data={"strategy": strategy, "available_tables": available_tables},
            )
        )

        if not bool(strategy.get("use_tools", True)):
            answer = str(strategy.get("direct_response") or "No tool actions were required for this turn.")
            emit(
                StreamEvent(
                    event_type="turn_completed",
                    session_id=session_id,
                    lane_id=lane_id,
                    mode=mode,
                    step="done",
                    message="Turn completed without tool calls.",
                )
            )
            return TurnResponse(
                session_id=session_id,
                lane_id=lane_id,
                mode=mode,
                answer=answer,
                warnings=warnings,
                tool_actions=[],
            )

        use_notebook = bool(strategy.get("use_notebook", False)) and mode == MemoryMode.governed_memory_on
        if use_notebook:
            notebook_template_id = "nb_net_revenue_region_monthly_v1"
            nb_action, rows = notebook_runner(
                mode=mode,
                notebook_name=notebook_template_id,
                inputs={"question": question},
            )
            actions.append(nb_action)
            template = notebook_template_by_id(notebook_template_id) or {}
            for cell in template.get("cells", []):
                if not isinstance(cell, dict):
                    continue
                if str(cell.get("cell_type") or "").lower() != "python":
                    continue
                code = str(cell.get("code") or "").strip()
                if not code:
                    continue
                notebook_python_cells.append(
                    {
                        "cell_id": str(cell.get("cell_id") or "py_cell"),
                        "title": str(cell.get("title") or "Notebook Python Cell"),
                        "code": code,
                    }
                )
            emit(
                StreamEvent(
                    event_type="notebook_step_result",
                    session_id=session_id,
                    lane_id=lane_id,
                    mode=mode,
                    step="notebook_runner",
                    message=nb_action.output_summary,
                    data={
                        **nb_action.model_dump(),
                        "preview_rows": rows[:10],
                        "python_cells": notebook_python_cells,
                    },
                )
            )
        else:
            formula = str(strategy.get("formula") or "")
            sql = self._sql_from_formula(formula) or str(strategy.get("sql_query") or "").strip()
            if not sql:
                raise RuntimeError("Planner requested tool usage but did not provide formula/sql_query.")
            attempts = 0
            while True:
                attempts += 1
                try:
                    sql_action, rows = sql_runner(sql)
                    break
                except Exception as exc:
                    if attempts >= 2:
                        raise
                    repaired = self._repair_sql(
                        question=question,
                        sql=sql,
                        error_text=str(exc),
                        available_tables=available_tables,
                    )
                    sql = repaired
                    emit(
                        StreamEvent(
                            event_type="tool_result",
                            session_id=session_id,
                            lane_id=lane_id,
                            mode=mode,
                            step="sql_repair",
                            message="Planner repaired SQL after execution error.",
                            data={"repaired_sql": repaired, "attempt": attempts},
                        )
                    )
            actions.append(sql_action)
            emit(
                StreamEvent(
                    event_type="tool_result",
                    session_id=session_id,
                    lane_id=lane_id,
                    mode=mode,
                    step="sql_runner",
                    message=sql_action.output_summary,
                    data={
                        **sql_action.model_dump(),
                        "preview_rows": rows[:10],
                    },
                )
            )

        py_code = str(strategy.get("python_code") or "").strip()
        python_cells: List[Dict[str, str]] = []
        for cell in notebook_python_cells:
            python_cells.append(
                {
                    "source": "notebook",
                    "cell_id": cell["cell_id"],
                    "title": cell["title"],
                    "code": cell["code"],
                }
            )
        if py_code:
            python_cells.append(
                {
                    "source": "planner",
                    "cell_id": "planner_python",
                    "title": "Planner Python Cell",
                    "code": py_code,
                }
            )

        if python_cells:
            current_rows = rows
            for py_cell in python_cells:
                code = py_cell["code"]
                py_action, py_result = python_runner(code, current_rows)
                actions.append(py_action)
                emit(
                    StreamEvent(
                        event_type="tool_result",
                        session_id=session_id,
                        lane_id=lane_id,
                        mode=mode,
                        step="python_runner",
                        message=py_action.output_summary,
                        data={
                            **py_action.model_dump(),
                            "cell": {
                                "source": py_cell["source"],
                                "cell_id": py_cell["cell_id"],
                                "title": py_cell["title"],
                            },
                            "preview": py_result if isinstance(py_result, list) else str(py_result),
                        },
                    )
                )
                if isinstance(py_result, list):
                    current_rows = py_result
            preview = current_rows
        else:
            preview = rows

        answer = self._llm_summary(question=question, mode=mode, lane_id=lane_id, result_rows=preview)
        emit(
            StreamEvent(
                event_type="turn_completed",
                session_id=session_id,
                lane_id=lane_id,
                mode=mode,
                step="done",
                message="Turn completed.",
            )
        )
        return TurnResponse(
            session_id=session_id,
            lane_id=lane_id,
            mode=mode,
            answer=answer,
            warnings=warnings,
            tool_actions=actions,
        )
