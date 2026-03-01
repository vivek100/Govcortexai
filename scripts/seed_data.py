"""
Seed initial data for GovCortexAI demo
"""
import sys
import os
import hashlib
import random
from datetime import date, timedelta

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.database.connection import get_snowflake_connection


def seed_approved_cells(conn):
    """Seed pre-approved calculation cells"""
    print("\n📊 Seeding approved cells...")
    
    approved_cells = [
        {
            "cell_id": "cell_001",
            "cell_type": "sql",
            "name": "gross_revenue_monthly",
            "description": "Total gross revenue grouped by month",
            "code": "SELECT DATE_TRUNC('month', order_date) AS month, SUM(amount) AS gross_revenue FROM orders GROUP BY 1 ORDER BY 1",
            "tags": ["revenue", "monthly", "finance"],
            "requested_by": "system",
            "status": "approved",
            "approved_by": "data-team@company.com"
        },
        {
            "cell_id": "cell_002",
            "cell_type": "sql",
            "name": "net_revenue_monthly",
            "description": "Net revenue after refunds and chargebacks by month",
            "code": "SELECT DATE_TRUNC('month', order_date) AS month, SUM(amount - refund - chargeback) AS net_revenue FROM orders GROUP BY 1 ORDER BY 1",
            "tags": ["revenue", "monthly", "finance", "net"],
            "requested_by": "system",
            "status": "approved",
            "approved_by": "data-team@company.com"
        },
        {
            "cell_id": "cell_003",
            "cell_type": "sql",
            "name": "revenue_by_region",
            "description": "Total revenue broken down by geographic region",
            "code": "SELECT region, SUM(amount) AS total_revenue FROM orders GROUP BY 1 ORDER BY 2 DESC",
            "tags": ["revenue", "region", "geography"],
            "requested_by": "system",
            "status": "approved",
            "approved_by": "data-team@company.com"
        },
        {
            "cell_id": "cell_004",
            "cell_type": "sql",
            "name": "customer_count_by_region",
            "description": "Number of customers in each region",
            "code": "SELECT region, COUNT(DISTINCT customer_id) AS customer_count FROM customers GROUP BY 1 ORDER BY 2 DESC",
            "tags": ["customers", "region", "count"],
            "requested_by": "system",
            "status": "approved",
            "approved_by": "data-team@company.com"
        }
    ]
    
    cursor = conn.cursor()
    
    for cell in approved_cells:
        code_hash = hashlib.sha256(cell["code"].encode()).hexdigest()
        # Convert tags to JSON array string
        import json
        tags_json = json.dumps(cell["tags"])
        
        cursor.execute("""
            INSERT INTO bi_cells (
                cell_id, cell_type, name, description, code, code_hash, 
                status, approved_by, approved_at, version, tags, requested_by
            )
            SELECT %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP(), 1, 
                   PARSE_JSON(%s), %s
        """, (
            cell["cell_id"],
            cell["cell_type"],
            cell["name"],
            cell["description"],
            cell["code"],
            code_hash,
            cell["status"],
            cell["approved_by"],
            tags_json,
            cell["requested_by"]
        ))
        print(f"  ✅ {cell['name']}")
    
    conn.commit()
    cursor.close()
    print(f"✅ Seeded {len(approved_cells)} approved cells")


def seed_customers(conn):
    """Seed sample customer data"""
    print("\n👥 Seeding customer data...")
    
    cursor = conn.cursor()
    regions = ['US_EAST', 'US_WEST', 'EUROPE', 'ASIA']
    plan_types = ['FREE', 'BASIC', 'PREMIUM', 'ENTERPRISE']
    start_date = date.today() - timedelta(days=365)
    
    customers_to_insert = []
    for i in range(1, 101):  # 100 customers
        signup_date = start_date + timedelta(days=random.randint(0, 365))
        customers_to_insert.append((
            f"CUST_{i:03d}",
            signup_date,
            random.choice(regions),
            random.choice(plan_types)
        ))
    
    cursor.executemany("""
        INSERT INTO customers (customer_id, signup_date, region, plan_type)
        VALUES (%s, %s, %s, %s)
    """, customers_to_insert)
    
    conn.commit()
    cursor.close()
    print(f"✅ Seeded {len(customers_to_insert)} customers")


def seed_orders(conn):
    """Seed sample order data"""
    print("\n🛒 Seeding order data...")
    
    cursor = conn.cursor()
    regions = ['US_EAST', 'US_WEST', 'EUROPE', 'ASIA']
    start_date = date.today() - timedelta(days=180)
    
    orders_to_insert = []
    for i in range(1, 501):  # 500 orders
        order_date = start_date + timedelta(days=random.randint(0, 180))
        customer_id = f"CUST_{random.randint(1, 100):03d}"
        amount = round(random.uniform(50, 5000), 2)
        
        # 10% chance of refund
        refund = round(random.uniform(0, 50), 2) if random.random() < 0.1 else 0
        
        # 5% chance of chargeback
        chargeback = round(random.uniform(0, 100), 2) if random.random() < 0.05 else 0
        
        orders_to_insert.append((
            f"ORD_{i:05d}",
            order_date,
            customer_id,
            amount,
            refund,
            chargeback,
            random.choice(regions)
        ))
    
    cursor.executemany("""
        INSERT INTO orders (order_id, order_date, customer_id, amount, refund, chargeback, region)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, orders_to_insert)
    
    conn.commit()
    cursor.close()
    print(f"✅ Seeded {len(orders_to_insert)} orders")


def main():
    """Main seeding function"""
    print("=" * 60)
    print("Seeding Snowflake database...")
    print("=" * 60)
    
    conn = get_snowflake_connection()
    cursor = conn.cursor()
    
    # Use database, schema, and warehouse
    cursor.execute("USE DATABASE GOVCORTEX")
    cursor.execute("USE SCHEMA PUBLIC")
    cursor.execute("USE WAREHOUSE DEFAULT_WH")
    cursor.close()
    
    try:
        seed_approved_cells(conn)
        seed_customers(conn)
        seed_orders(conn)
        
        print("\n" + "=" * 60)
        print("✅ Database seeding complete!")
        print("=" * 60)
        print("\nYou can now query:")
        print("  SELECT * FROM bi_cells;")
        print("  SELECT * FROM orders LIMIT 10;")
        print("  SELECT * FROM customers LIMIT 10;")
        return 0
    except Exception as e:
        print(f"\n❌ Seeding failed: {e}")
        import traceback
        traceback.print_exc()
        return 1
    finally:
        conn.close()


if __name__ == "__main__":
    sys.exit(main())
