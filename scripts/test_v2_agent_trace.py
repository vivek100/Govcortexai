"""
Run an end-to-end V2 dual-lane trace test and persist detailed logs.

Usage examples:
  py scripts/test_v2_agent_trace.py
  py scripts/test_v2_agent_trace.py --mode governed_memory_on --question "show monthly revenue by region"
  py scripts/test_v2_agent_trace.py --driver http --base-url http://localhost:8002
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import traceback
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _write_log(payload: Dict[str, Any]) -> Path:
    log_dir = Path("logs")
    log_dir.mkdir(parents=True, exist_ok=True)
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    path = log_dir / f"v2_trace_{ts}.json"
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


def _run_http(base_url: str, question: str, mode: str, session_id: str) -> Dict[str, Any]:
    import requests

    result: Dict[str, Any] = {
        "driver": "http",
        "base_url": base_url,
        "session_id": session_id,
        "question": question,
        "mode": mode,
        "started_at": _now_iso(),
    }

    tools = requests.get(f"{base_url}/api/v2/tools/status", timeout=30)
    result["tools_status_http"] = {"status_code": tools.status_code, "body": tools.json() if tools.ok else tools.text}
    tools.raise_for_status()

    dual = requests.post(
        f"{base_url}/api/v2/chat/turns/dual",
        json={"session_id": session_id, "mode": mode, "message": question},
        timeout=120,
    )
    result["dual_turn_http"] = {"status_code": dual.status_code, "body": dual.json() if dual.ok else dual.text}
    dual.raise_for_status()

    left = requests.get(f"{base_url}/api/v2/chat/events/{session_id}/left", params={"cursor": 0}, timeout=30)
    right = requests.get(f"{base_url}/api/v2/chat/events/{session_id}/right", params={"cursor": 0}, timeout=30)
    result["left_events_http"] = {"status_code": left.status_code, "body": left.json() if left.ok else left.text}
    result["right_events_http"] = {"status_code": right.status_code, "body": right.json() if right.ok else right.text}
    left.raise_for_status()
    right.raise_for_status()

    result["completed_at"] = _now_iso()
    return result


def _run_testclient(question: str, mode: str, session_id: str) -> Dict[str, Any]:
    # Enforce strict mode if caller set it in environment.
    result: Dict[str, Any] = {
        "driver": "testclient",
        "session_id": session_id,
        "question": question,
        "mode": mode,
        "started_at": _now_iso(),
        "env": {
            "GOVCORTEX_DISABLE_CREWAI": os.getenv("GOVCORTEX_DISABLE_CREWAI", ""),
            "COMPOSIO_API_KEY_set": bool(os.getenv("COMPOSIO_API_KEY")),
        },
    }

    from fastapi.testclient import TestClient
    from src_v2.api.main import app

    client = TestClient(app)

    tools = client.get("/api/v2/tools/status")
    result["tools_status_http"] = {"status_code": tools.status_code, "body": tools.json() if tools.status_code == 200 else tools.text}
    if tools.status_code != 200:
        raise RuntimeError(f"tools status failed: {tools.status_code}")

    dual = client.post(
        "/api/v2/chat/turns/dual",
        json={"session_id": session_id, "mode": mode, "message": question},
    )
    result["dual_turn_http"] = {"status_code": dual.status_code, "body": dual.json() if dual.status_code == 200 else dual.text}
    if dual.status_code != 200:
        raise RuntimeError(f"dual turn failed: {dual.status_code}")

    left = client.get(f"/api/v2/chat/events/{session_id}/left", params={"cursor": 0})
    right = client.get(f"/api/v2/chat/events/{session_id}/right", params={"cursor": 0})
    result["left_events_http"] = {"status_code": left.status_code, "body": left.json() if left.status_code == 200 else left.text}
    result["right_events_http"] = {"status_code": right.status_code, "body": right.json() if right.status_code == 200 else right.text}
    if left.status_code != 200 or right.status_code != 200:
        raise RuntimeError("failed to fetch events")

    result["completed_at"] = _now_iso()
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="V2 dual-lane trace test")
    parser.add_argument("--driver", choices=["testclient", "http"], default="testclient")
    parser.add_argument("--base-url", default="http://localhost:8002")
    parser.add_argument("--question", default="Show monthly net revenue by region for last quarter.")
    parser.add_argument("--mode", choices=["governed_memory_off", "governed_memory_on"], default="governed_memory_on")
    parser.add_argument("--session-id", default=f"trace-{uuid.uuid4().hex[:10]}")
    args = parser.parse_args()

    payload: Dict[str, Any] = {}
    try:
        if args.driver == "http":
            payload = _run_http(base_url=args.base_url, question=args.question, mode=args.mode, session_id=args.session_id)
        else:
            payload = _run_testclient(question=args.question, mode=args.mode, session_id=args.session_id)

        path = _write_log(payload)
        print(f"TRACE_LOG={path}")
        print("TRACE_STATUS=PASS")
        return 0
    except Exception as exc:
        payload = payload or {}
        payload["error"] = str(exc)
        payload["traceback"] = traceback.format_exc()
        payload["failed_at"] = _now_iso()
        path = _write_log(payload)
        print(f"TRACE_LOG={path}")
        print("TRACE_STATUS=FAIL")
        print(f"ERROR={exc}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
