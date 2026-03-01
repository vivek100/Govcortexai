"""Validate showcase flows for memory OFF divergence and memory ON convergence."""
from __future__ import annotations

import json
import sys
import uuid
from pathlib import Path
from typing import Any, Dict, List

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(REPO_ROOT / ".env", override=True)

if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from fastapi.testclient import TestClient  # noqa: E402
from src_v2.api.main import app  # noqa: E402


def _tool_names(item: Dict[str, Any]) -> List[str]:
    return [a.get("name", "") for a in item.get("tool_actions", [])]


def _run_dual(client: TestClient, mode: str, question: str) -> Dict[str, Any]:
    session_id = f"showcase-{mode}-{uuid.uuid4().hex[:8]}"
    res = client.post(
        "/api/v2/chat/turns/dual",
        json={"session_id": session_id, "mode": mode, "message": question},
        timeout=180,
    )
    out = {"session_id": session_id, "status_code": res.status_code}
    if res.status_code != 200:
        out["error"] = res.text
        return out
    body = res.json()
    out["responses"] = body
    out["left_tools"] = _tool_names(next(x for x in body if x["lane_id"] == "left"))
    out["right_tools"] = _tool_names(next(x for x in body if x["lane_id"] == "right"))
    return out


def main() -> int:
    client = TestClient(app)
    results: Dict[str, Any] = {}

    status = client.get("/api/v2/tools/status")
    results["tools_status"] = status.json() if status.status_code == 200 else {"error": status.text}
    if status.status_code != 200:
        print(json.dumps(results, indent=2))
        return 1

    if not results["tools_status"]["composio_snowflake"]["ready"]:
        results["error"] = "Composio Snowflake not ready"
        print(json.dumps(results, indent=2))
        return 1

    question = "Show monthly revenue by region for last quarter."
    off = _run_dual(client, "governed_memory_off", question)
    on = _run_dual(client, "governed_memory_on", question)
    results["memory_off"] = off
    results["memory_on"] = on

    checks = {
        "off_ok": off.get("status_code") == 200,
        "on_ok": on.get("status_code") == 200,
        "on_uses_notebook_left": "notebook_runner" in on.get("left_tools", []),
        "on_uses_notebook_right": "notebook_runner" in on.get("right_tools", []),
        "off_no_notebook_left": "notebook_runner" not in off.get("left_tools", []),
        "off_no_notebook_right": "notebook_runner" not in off.get("right_tools", []),
    }
    results["checks"] = checks
    results["pass"] = all(checks.values())

    print(json.dumps(results, indent=2))
    return 0 if results["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
