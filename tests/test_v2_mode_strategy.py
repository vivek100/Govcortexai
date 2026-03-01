"""Unit tests for mode strategy normalization in the ReAct agent."""
from __future__ import annotations

import json
import unittest
from unittest.mock import patch

from src_v2.models.contracts import MemoryMode
from src_v2.orchestrator.react_agent import ReActAnalyticsAgent


class TestModeStrategy(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.agent = ReActAnalyticsAgent()

    def test_memory_off_forces_notebook_false(self) -> None:
        payload = {
            "use_tools": True,
            "use_notebook": True,
            "sql_query": "SELECT 1",
            "python_code": "",
            "direct_response": "",
        }
        with patch.object(self.agent, "_run_task", return_value=json.dumps(payload)):
            strategy = self.agent._decide_action(
                "Show revenue", MemoryMode.governed_memory_off, "left", ["orders", "customers"]
            )
            self.assertFalse(strategy["use_notebook"])

    def test_memory_on_forces_notebook_true_when_tools_used(self) -> None:
        payload = {
            "use_tools": True,
            "use_notebook": False,
            "sql_query": "SELECT 1",
            "python_code": "",
            "direct_response": "",
        }
        with patch.object(self.agent, "_run_task", return_value=json.dumps(payload)):
            strategy = self.agent._decide_action(
                "Show revenue", MemoryMode.governed_memory_on, "left", ["orders", "customers"]
            )
            self.assertTrue(strategy["use_notebook"])

    def test_python_import_code_is_stripped(self) -> None:
        payload = {
            "use_tools": True,
            "use_notebook": False,
            "sql_query": "SELECT 1",
            "python_code": "import matplotlib\nresult = preview_df",
            "direct_response": "",
        }
        with patch.object(self.agent, "_run_task", return_value=json.dumps(payload)):
            strategy = self.agent._decide_action(
                "Show revenue", MemoryMode.governed_memory_off, "left", ["orders", "customers"]
            )
            self.assertEqual(strategy["python_code"], "")


if __name__ == "__main__":
    unittest.main()
