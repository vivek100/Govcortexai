"""Unit tests for emitted V2 trace payloads in run_turn."""
from __future__ import annotations

import unittest
import sys
import types
from unittest.mock import patch

from src_v2.models.contracts import MemoryMode, StreamEvent, ToolAction


# Keep tests runnable without installing CrewAI runtime.
if "crewai" not in sys.modules:
    crewai_stub = types.ModuleType("crewai")

    class _DummyAgent:
        def __init__(self, *args, **kwargs):
            pass

    class _DummyTask:
        def __init__(self, *args, **kwargs):
            pass

    class _DummyCrew:
        def __init__(self, *args, **kwargs):
            pass

        def kickoff(self):
            return "{}"

    class _DummyProcess:
        sequential = "sequential"

    crewai_stub.Agent = _DummyAgent
    crewai_stub.Task = _DummyTask
    crewai_stub.Crew = _DummyCrew
    crewai_stub.Process = _DummyProcess
    sys.modules["crewai"] = crewai_stub

from src_v2.orchestrator.react_agent import ReActAnalyticsAgent


class TestV2TracePayloads(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.agent = ReActAnalyticsAgent()

    def _collect_emit(self):
        events: list[StreamEvent] = []

        def _emit(event: StreamEvent) -> None:
            events.append(event)

        return events, _emit

    def test_sql_runner_event_contains_preview_rows(self) -> None:
        schema_action = ToolAction(
            name="schema_explorer",
            input={"question": "q"},
            output_summary="Schema exploration completed in GOVCORTEX.PUBLIC. Tables: ORDERS, CUSTOMERS.",
        )
        sql_action = ToolAction(
            name="sql_runner",
            input={"sql": "SELECT 1 AS x LIMIT 25"},
            output_summary="Executed guarded SQL via Composio Snowflake with 1 preview rows.",
        )
        rows = [{"X": 1}]
        strategy = {
            "use_tools": True,
            "use_notebook": False,
            "formula": "gross_revenue",
            "sql_query": "",
            "python_code": "",
            "direct_response": "",
        }

        events, emit = self._collect_emit()
        with (
            patch("src_v2.orchestrator.react_agent.schema_explorer", return_value=schema_action),
            patch("src_v2.orchestrator.react_agent.sql_runner", return_value=(sql_action, rows)),
            patch.object(self.agent, "_decide_action", return_value=strategy),
            patch.object(self.agent, "_llm_summary", return_value="ok"),
        ):
            resp = self.agent.run_turn("sess-1", "left", MemoryMode.governed_memory_off, "show revenue", emit)

        self.assertEqual(resp.answer, "ok")
        sql_event = next(e for e in events if e.step == "sql_runner")
        self.assertEqual(sql_event.data["input"]["sql"], "SELECT 1 AS x LIMIT 25")
        self.assertEqual(sql_event.data["preview_rows"], rows)

    def test_notebook_runner_event_contains_preview_rows(self) -> None:
        schema_action = ToolAction(
            name="schema_explorer",
            input={"question": "q"},
            output_summary="Schema exploration completed in GOVCORTEX.PUBLIC. Tables: ORDERS, CUSTOMERS.",
        )
        notebook_action = ToolAction(
            name="notebook_runner",
            input={"template": "net_revenue_by_region_monthly_v1", "inputs": {"question": "q"}},
            output_summary="Executed approved notebook template.",
        )
        rows = [{"MONTH": "2025-09-01", "REGION": "US_EAST", "CANONICAL_NET_REVENUE": "100.00"}]
        strategy = {
            "use_tools": True,
            "use_notebook": True,
            "formula": "net_revenue",
            "sql_query": "",
            "python_code": "",
            "direct_response": "",
        }

        events, emit = self._collect_emit()
        with (
            patch("src_v2.orchestrator.react_agent.schema_explorer", return_value=schema_action),
            patch("src_v2.orchestrator.react_agent.notebook_runner", return_value=(notebook_action, rows)),
            patch("src_v2.orchestrator.react_agent.notebook_template_by_id", return_value={"cells": []}),
            patch.object(self.agent, "_decide_action", return_value=strategy),
            patch.object(self.agent, "_llm_summary", return_value="ok"),
        ):
            resp = self.agent.run_turn("sess-2", "right", MemoryMode.governed_memory_on, "show revenue", emit)

        self.assertEqual(resp.answer, "ok")
        notebook_event = next(e for e in events if e.step == "notebook_runner")
        self.assertEqual(notebook_event.data["input"]["template"], "net_revenue_by_region_monthly_v1")
        self.assertEqual(notebook_event.data["preview_rows"], rows)

    def test_python_runner_event_contains_code_and_preview(self) -> None:
        schema_action = ToolAction(
            name="schema_explorer",
            input={"question": "q"},
            output_summary="Schema exploration completed in GOVCORTEX.PUBLIC. Tables: ORDERS, CUSTOMERS.",
        )
        sql_action = ToolAction(
            name="sql_runner",
            input={"sql": "SELECT 1 AS x LIMIT 25"},
            output_summary="Executed guarded SQL via Composio Snowflake with 1 preview rows.",
        )
        py_action = ToolAction(
            name="python_runner",
            input={"code": "result = preview_df"},
            output_summary="Executed python transform over preview dataset.",
        )
        sql_rows = [{"X": 1}]
        py_rows = [{"X": 1}]
        strategy = {
            "use_tools": True,
            "use_notebook": False,
            "formula": "gross_revenue",
            "sql_query": "",
            "python_code": "result = preview_df",
            "direct_response": "",
        }

        events, emit = self._collect_emit()
        with (
            patch("src_v2.orchestrator.react_agent.schema_explorer", return_value=schema_action),
            patch("src_v2.orchestrator.react_agent.sql_runner", return_value=(sql_action, sql_rows)),
            patch("src_v2.orchestrator.react_agent.python_runner", return_value=(py_action, py_rows)),
            patch.object(self.agent, "_decide_action", return_value=strategy),
            patch.object(self.agent, "_llm_summary", return_value="ok"),
        ):
            resp = self.agent.run_turn("sess-3", "left", MemoryMode.governed_memory_off, "show revenue", emit)

        self.assertEqual(resp.answer, "ok")
        py_event = next(e for e in events if e.step == "python_runner")
        self.assertEqual(py_event.data["input"]["code"], "result = preview_df")
        self.assertEqual(py_event.data["preview"], py_rows)

    def test_memory_on_runs_notebook_python_cells(self) -> None:
        schema_action = ToolAction(
            name="schema_explorer",
            input={"question": "q"},
            output_summary="Schema exploration completed in GOVCORTEX.PUBLIC. Tables: ORDERS, CUSTOMERS.",
        )
        notebook_action = ToolAction(
            name="notebook_runner",
            input={"template": "nb_net_revenue_region_monthly_v1", "inputs": {"question": "q"}},
            output_summary="Executed approved notebook template.",
        )
        py_action = ToolAction(
            name="python_runner",
            input={"code": "result = preview_df"},
            output_summary="Executed python transform over preview dataset.",
        )
        rows = [{"MONTH": "2025-09-01", "REGION": "US_EAST", "CANONICAL_NET_REVENUE": "100.00"}]
        py_rows = [{"MONTH": "2025-09-01", "REGION": "US_EAST", "CANONICAL_NET_REVENUE": "100.00"}]
        strategy = {
            "use_tools": True,
            "use_notebook": True,
            "formula": "net_revenue",
            "sql_query": "",
            "python_code": "",
            "direct_response": "",
        }
        template = {
            "template_id": "nb_net_revenue_region_monthly_v1",
            "cells": [
                {
                    "cell_id": "py_01",
                    "cell_type": "python",
                    "title": "MoM Prep",
                    "code": "result = preview_df",
                }
            ],
        }

        events, emit = self._collect_emit()
        with (
            patch("src_v2.orchestrator.react_agent.schema_explorer", return_value=schema_action),
            patch("src_v2.orchestrator.react_agent.notebook_runner", return_value=(notebook_action, rows)),
            patch("src_v2.orchestrator.react_agent.notebook_template_by_id", return_value=template),
            patch("src_v2.orchestrator.react_agent.python_runner", return_value=(py_action, py_rows)),
            patch.object(self.agent, "_decide_action", return_value=strategy),
            patch.object(self.agent, "_llm_summary", return_value="ok"),
        ):
            resp = self.agent.run_turn("sess-4", "left", MemoryMode.governed_memory_on, "show revenue", emit)

        self.assertEqual(resp.answer, "ok")
        py_event = next(e for e in events if e.step == "python_runner")
        self.assertEqual(py_event.data["cell"]["source"], "notebook")
        self.assertEqual(py_event.data["input"]["code"], "result = preview_df")


if __name__ == "__main__":
    unittest.main()
