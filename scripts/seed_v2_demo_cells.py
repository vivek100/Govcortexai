"""Seed additional V2 demo cells for memory library showcase."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

load_dotenv(Path(".env").resolve(), override=True)

from src.database.connection import get_snowflake_connection


DEMO_CELLS = [
    {
        "cell_id": "cell_101",
        "cell_type": "sql",
        "name": "gross_revenue_by_region_monthly",
        "description": "Monthly gross revenue by region (SUM(amount)).",
        "code": "SELECT DATE_TRUNC('month', order_date) AS month, region, SUM(amount) AS gross_revenue FROM orders GROUP BY 1,2 ORDER BY 1,2",
        "tags": ["demo_v2", "revenue", "gross", "monthly", "region"],
        "status": "approved",
        "approved_by": "data-team@company.com",
    },
    {
        "cell_id": "cell_102",
        "cell_type": "sql",
        "name": "net_revenue_by_region_monthly_canonical",
        "description": "Monthly canonical net revenue by region (amount-refund-chargeback).",
        "code": "SELECT DATE_TRUNC('month', order_date) AS month, region, SUM(amount - refund - chargeback) AS net_revenue FROM orders GROUP BY 1,2 ORDER BY 1,2",
        "tags": ["demo_v2", "revenue", "net", "monthly", "region", "canonical"],
        "status": "approved",
        "approved_by": "data-team@company.com",
    },
    {
        "cell_id": "cell_103",
        "cell_type": "python",
        "name": "mom_growth_from_monthly_revenue",
        "description": "Compute MoM growth % from monthly revenue preview.",
        "code": "result = preview_df.sort_values('month').assign(mom_growth_pct=lambda d: d['net_revenue'].pct_change() * 100)",
        "tags": ["demo_v2", "python", "mom", "growth", "revenue"],
        "status": "approved",
        "approved_by": "data-team@company.com",
    },
    {
        "cell_id": "cell_104",
        "cell_type": "sql",
        "name": "refund_rate_by_region_monthly",
        "description": "Monthly refund rate by region.",
        "code": "SELECT DATE_TRUNC('month', order_date) AS month, region, SUM(refund) / NULLIF(SUM(amount),0) AS refund_rate FROM orders GROUP BY 1,2 ORDER BY 1,2",
        "tags": ["demo_v2", "refund", "rate", "monthly", "region"],
        "status": "approved",
        "approved_by": "data-team@company.com",
    },
]


def upsert_demo_cells() -> int:
    conn = get_snowflake_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("USE DATABASE GOVCORTEX")
        cursor.execute("USE SCHEMA PUBLIC")
        cursor.execute("USE WAREHOUSE DEFAULT_WH")

        inserted = 0
        updated = 0
        for cell in DEMO_CELLS:
            code_hash = hashlib.sha256(cell["code"].encode()).hexdigest()
            tags_json = json.dumps(cell["tags"])
            cursor.execute("SELECT COUNT(*) FROM bi_cells WHERE cell_id = %s", (cell["cell_id"],))
            exists = cursor.fetchone()[0] > 0

            if exists:
                cursor.execute(
                    """
                    UPDATE bi_cells
                    SET
                        cell_type = %s,
                        name = %s,
                        description = %s,
                        code = %s,
                        code_hash = %s,
                        tags = PARSE_JSON(%s),
                        status = %s,
                        approved_by = %s,
                        approved_at = CURRENT_TIMESTAMP(),
                        updated_at = CURRENT_TIMESTAMP()
                    WHERE cell_id = %s
                    """,
                    (
                        cell["cell_type"],
                        cell["name"],
                        cell["description"],
                        cell["code"],
                        code_hash,
                        tags_json,
                        cell["status"],
                        cell["approved_by"],
                        cell["cell_id"],
                    ),
                )
                updated += 1
            else:
                cursor.execute(
                    """
                    INSERT INTO bi_cells (
                        cell_id, cell_type, name, description, code, code_hash,
                        status, approved_by, approved_at, version, tags, requested_by
                    )
                    SELECT %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP(), 1, PARSE_JSON(%s), %s
                    """,
                    (
                        cell["cell_id"],
                        cell["cell_type"],
                        cell["name"],
                        cell["description"],
                        cell["code"],
                        code_hash,
                        cell["status"],
                        cell["approved_by"],
                        tags_json,
                        "system_v2",
                    ),
                )
                inserted += 1

        conn.commit()
        print(f"Inserted: {inserted}, Updated: {updated}")
        return 0
    except Exception as exc:
        conn.rollback()
        print(f"Failed to seed V2 demo cells: {exc}")
        return 1
    finally:
        cursor.close()
        conn.close()


if __name__ == "__main__":
    sys.exit(upsert_demo_cells())
