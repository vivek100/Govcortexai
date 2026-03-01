"""Tests for python_runner dataframe normalization behavior."""
from __future__ import annotations

import unittest

from src_v2.orchestrator.tools import python_runner


class TestPythonRunner(unittest.TestCase):
    def test_uppercase_snowflake_columns_are_lowercased_for_cells(self) -> None:
        rows = [
            {"MONTH": "2025-09-01", "REGION": "US_EAST", "CANONICAL_NET_REVENUE": "100.00"},
            {"MONTH": "2025-08-01", "REGION": "US_EAST", "CANONICAL_NET_REVENUE": "90.00"},
        ]
        code = "result = preview_df.sort_values(['month', 'region'])"

        action, result = python_runner(code, rows)

        self.assertEqual(action.name, "python_runner")
        self.assertIsInstance(result, list)
        self.assertGreaterEqual(len(result), 1)
        self.assertIn("month", result[0])
        self.assertIn("region", result[0])

    def test_query_result_alias_is_available(self) -> None:
        rows = [{"MONTH": "2025-09-01", "REGION": "US_EAST"}]
        code = "result = query_result"

        _, result = python_runner(code, rows)

        self.assertIsInstance(result, list)
        self.assertEqual(len(result), 1)


if __name__ == "__main__":
    unittest.main()
