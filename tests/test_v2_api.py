"""Integration tests for V2 API endpoints."""
from __future__ import annotations

import os
import unittest
import uuid

from fastapi.testclient import TestClient

# Keep tests deterministic and offline-friendly.
os.environ["GOVCORTEX_DISABLE_CREWAI"] = "1"

from src_v2.api.main import app  # noqa: E402


class TestV2Api(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.client = TestClient(app)

    def _session_id(self) -> str:
        return f"test-{uuid.uuid4().hex[:10]}"

    def test_health(self) -> None:
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertEqual(body["status"], "healthy")
        self.assertEqual(body["service"], "GovCortexAI V2")

    def test_tools_status(self) -> None:
        response = self.client.get("/api/v2/tools/status")
        self.assertEqual(response.status_code, 200)
        body = response.json()
        self.assertIn("composio_snowflake", body)
        self.assertIn("ready", body["composio_snowflake"])
        self.assertIn("reason", body["composio_snowflake"])

    def test_single_turn_off_mode(self) -> None:
        session_id = self._session_id()
        payload = {
            "session_id": session_id,
            "lane_id": "left",
            "mode": "governed_memory_off",
            "message": "Show monthly net revenue by region.",
        }
        response = self.client.post("/api/v2/chat/turn", json=payload)
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(body["session_id"], session_id)
        self.assertEqual(body["lane_id"], "left")
        self.assertIn("answer", body)
        self.assertIsInstance(body["tool_actions"], list)

    def test_dual_turn_on_mode(self) -> None:
        session_id = self._session_id()
        payload = {
            "session_id": session_id,
            "mode": "governed_memory_on",
            "message": "Show monthly net revenue by region.",
        }
        response = self.client.post("/api/v2/chat/turns/dual", json=payload)
        self.assertEqual(response.status_code, 200, response.text)
        body = response.json()
        self.assertEqual(len(body), 2)
        lane_ids = {item["lane_id"] for item in body}
        self.assertEqual(lane_ids, {"left", "right"})
        for item in body:
            self.assertIn("answer", item)
            self.assertIsInstance(item["tool_actions"], list)

    def test_events_and_session_snapshot(self) -> None:
        session_id = self._session_id()
        payload = {
            "session_id": session_id,
            "mode": "governed_memory_off",
            "message": "Revenue trend by month.",
        }
        dual = self.client.post("/api/v2/chat/turns/dual", json=payload)
        self.assertEqual(dual.status_code, 200, dual.text)

        events_left = self.client.get(f"/api/v2/chat/events/{session_id}/left", params={"cursor": 0})
        self.assertEqual(events_left.status_code, 200, events_left.text)
        left_body = events_left.json()
        self.assertGreaterEqual(len(left_body["events"]), 1)
        self.assertGreaterEqual(left_body["next_cursor"], 1)

        snapshot = self.client.get(f"/api/v2/chat/session/{session_id}")
        self.assertEqual(snapshot.status_code, 200, snapshot.text)
        snap_body = snapshot.json()
        self.assertEqual(snap_body["session_id"], session_id)
        self.assertGreaterEqual(len(snap_body["lanes"]), 2)


if __name__ == "__main__":
    unittest.main()
