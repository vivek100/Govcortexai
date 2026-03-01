"""
Smoke test to verify all connections work
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from src.config import settings
import snowflake.connector


def test_snowflake_connection():
    """Test Snowflake connection"""
    print("Testing Snowflake connection...")
    try:
        conn = snowflake.connector.connect(
            account=settings.snowflake_account,
            user=settings.snowflake_user,
            password=settings.snowflake_password,
            warehouse=settings.snowflake_warehouse,
            role=settings.snowflake_role
        )
        cursor = conn.cursor()
        cursor.execute("SELECT CURRENT_VERSION()")
        version = cursor.fetchone()[0]
        print(f"✅ Snowflake connected! Version: {version}")
        cursor.close()
        conn.close()
        return True
    except Exception as e:
        print(f"❌ Snowflake connection failed: {e}")
        return False


def test_environment_variables():
    """Test that all required environment variables are set"""
    print("\nChecking environment variables...")
    required_vars = [
        'snowflake_account',
        'snowflake_user',
        'snowflake_password',
        'composio_api_key',
        'openai_api_key'
    ]
    
    all_set = True
    for var in required_vars:
        value = getattr(settings, var, None)
        if not value or value.startswith('your_'):
            print(f"❌ {var.upper()} not set properly")
            all_set = False
        else:
            print(f"✅ {var.upper()} is set")
    
    return all_set


def main():
    """Run all smoke tests"""
    print("=" * 60)
    print("GovCortexAI - Connection Smoke Tests")
    print("=" * 60)
    
    env_ok = test_environment_variables()
    sf_ok = test_snowflake_connection()
    
    print("\n" + "=" * 60)
    if env_ok and sf_ok:
        print("✅ All tests passed! Ready to proceed.")
        return 0
    else:
        print("❌ Some tests failed. Please check your .env file.")
        return 1


if __name__ == "__main__":
    sys.exit(main())
