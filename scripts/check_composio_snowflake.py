"""Diagnose Composio Snowflake setup in the current environment."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from dotenv import load_dotenv

load_dotenv(override=True)

try:
    from composio import Composio
except Exception as exc:
    print(f"COMPOSIO_IMPORT_ERROR={exc}")
    sys.exit(1)


def main() -> int:
    try:
        client = Composio()
    except Exception as exc:
        print(f"COMPOSIO_CLIENT_ERROR={exc}")
        return 1

    toolkits = ["SNOWFLAKE", "SNOWFLAKE_BASIC"]
    tools = client.tools.get_raw_composio_tools(toolkits=toolkits)
    slugs = [t.slug for t in tools]
    print("SNOWFLAKE_TOOLKITS_TRIED=" + json.dumps(toolkits))
    print(f"SNOWFLAKE_TOOL_COUNT={len(slugs)}")
    print("SNOWFLAKE_TOOL_SLUGS=" + json.dumps(slugs))

    accounts = client.connected_accounts.list(toolkit_slugs=toolkits)
    items = accounts.items
    print(f"SNOWFLAKE_CONNECTED_ACCOUNTS={len(items)}")
    for item in items:
        print(
            "ACCOUNT="
            + json.dumps(
                {
                    "id": item.id,
                    "status": item.status,
                    "toolkit": item.toolkit.slug if item.toolkit else None,
                    "user_id": item.user_id,
                }
            )
        )

    active = [x for x in items if x.status == "ACTIVE"]
    if not active:
        print("RESULT=FAIL_NO_ACTIVE_SNOWFLAKE_CONNECTED_ACCOUNT")
        return 2

    print("RESULT=OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
