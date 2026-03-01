"""
Setup Snowflake database schema
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.database.connection import execute_file


def main():
    """Run database schema setup"""
    print("=" * 60)
    print("Setting up Snowflake database schema...")
    print("=" * 60)
    
    schema_file = os.path.join(
        os.path.dirname(__file__),
        '..',
        'src',
        'database',
        'schemas.sql'
    )
    
    try:
        execute_file(schema_file)
        print("\n✅ Database schema setup complete!")
        print("\nCreated:")
        print("  - Database: GOVCORTEX")
        print("  - Tables: bi_cells, bi_reports, orders, customers")
        print("  - Cortex Search Service: cell_search_service")
        return 0
    except Exception as e:
        print(f"\n❌ Schema setup failed: {e}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
