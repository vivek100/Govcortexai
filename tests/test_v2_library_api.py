"""V2 library API tests for showcase endpoints."""
from __future__ import annotations

import unittest

from fastapi.testclient import TestClient

from src_v2.api.main import app


class TestV2LibraryApi(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def test_tools_status_shape(self) -> None:
        res = self.client.get("/api/v2/tools/status")
        self.assertEqual(res.status_code, 200, res.text)
        body = res.json()
        self.assertIn("composio_snowflake", body)
        self.assertIn("agent_runtime", body)
        self.assertIn("ready", body["composio_snowflake"])
        self.assertIn("llm_task_enabled", body["agent_runtime"])

    def test_library_notebooks(self) -> None:
        res = self.client.get("/api/v2/library/notebooks")
        self.assertEqual(res.status_code, 200, res.text)
        body = res.json()
        self.assertIn("items", body)
        self.assertGreaterEqual(body["total"], 2)
        template_ids = {item["template_id"] for item in body["items"]}
        self.assertIn("nb_net_revenue_region_monthly_v1", template_ids)

    def test_library_examples(self) -> None:
        res = self.client.get("/api/v2/library/examples")
        self.assertEqual(res.status_code, 200, res.text)
        body = res.json()
        self.assertIn("prompts", body)
        self.assertIn("snowflake_composio_usage", body)
        self.assertIn("python_cell_patterns", body)

    def test_library_cells(self) -> None:
        res = self.client.get("/api/v2/library/cells", params={"status": "approved", "limit": 50})
        self.assertEqual(res.status_code, 200, res.text)
        body = res.json()
        self.assertIn("items", body)
        self.assertGreater(body["total"], 0)
        first = body["items"][0]
        for key in ("cell_id", "cell_type", "name", "status"):
            self.assertIn(key, first)


if __name__ == "__main__":
    unittest.main()
