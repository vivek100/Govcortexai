"""Tests for hybrid cell evaluation and pending approval persistence."""
from __future__ import annotations

import unittest
from unittest.mock import patch

from src_v2.library.catalog import save_pending_cells
from src_v2.library.evaluation import classify_cells, latest_turn_events, mock_accuracy_report


class TestV2EvaluationFlow(unittest.TestCase):
    def test_latest_turn_events_returns_last_turn_slice(self) -> None:
        events = [
            {"event_type": "turn_started", "step": "start"},
            {"event_type": "tool_result", "step": "sql_runner"},
            {"event_type": "turn_completed", "step": "done"},
            {"event_type": "turn_started", "step": "start"},
            {"event_type": "tool_result", "step": "notebook_runner"},
            {"event_type": "turn_completed", "step": "done"},
        ]
        turn = latest_turn_events(events)
        self.assertEqual(len(turn), 3)
        self.assertEqual(turn[0]["step"], "start")
        self.assertEqual(turn[-1]["step"], "done")

    def test_classify_cells_hybrid_notebook_plus_planner(self) -> None:
        turn_events = [
            {
                "step": "notebook_runner",
                "data": {"input": {"template": "nb_net_revenue_region_monthly_v1"}},
            },
            {
                "step": "python_runner",
                "data": {
                    "input": {"code": "result = preview_df.sort_values(['month'])"},
                    "cell": {"source": "notebook", "title": "MoM Prep"},
                },
            },
            {
                "step": "python_runner",
                "data": {
                    "input": {"code": "result = preview_df.head(5)"},
                    "cell": {"source": "planner", "title": "Planner Python Cell"},
                },
            },
        ]
        out = classify_cells(turn_events)
        self.assertGreaterEqual(len(out["approved_cells"]), 1)
        self.assertGreaterEqual(len(out["proposed_cells"]), 1)

    def test_mock_accuracy_report_hybrid(self) -> None:
        approved = [{"code": "SELECT 1", "cell_type": "sql"}]
        proposed = [{"code": "result = preview_df", "cell_type": "python"}]
        report = mock_accuracy_report(approved, proposed)
        self.assertEqual(report["consistency"], "medium-high")
        self.assertEqual(report["is_mock"], True)
        self.assertAlmostEqual(report["accuracy_score"], 0.87, places=2)

    def test_save_pending_cells_success(self) -> None:
        proposed = [
            {
                "cell_id": "proposal_test_1",
                "cell_type": "python",
                "name": "Planner Python Cell",
                "description": "test",
                "code": "result = preview_df",
                "tags": ["demo"],
            }
        ]
        with patch("src_v2.library.catalog.execute_non_query", return_value=1):
            out = save_pending_cells(proposed, requested_by="tester")
        self.assertEqual(out["inserted_count"], 1)
        self.assertIn("proposal_test_1", out["inserted_cell_ids"])
        self.assertEqual(out["errors"], [])


if __name__ == "__main__":
    unittest.main()
