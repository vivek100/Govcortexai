"""
Snowflake connection management
"""
import snowflake.connector
from contextlib import contextmanager
from src.config import settings


def get_snowflake_connection():
    """
    Create a new Snowflake connection
    
    Returns:
        snowflake.connector.SnowflakeConnection: Active connection
    """
    conn = snowflake.connector.connect(
        account=settings.snowflake_account,
        user=settings.snowflake_user,
        password=settings.snowflake_password,
        warehouse=settings.snowflake_warehouse,
        database=settings.snowflake_database,
        schema=settings.snowflake_schema,
        role=settings.snowflake_role
    )
    return conn


@contextmanager
def snowflake_session():
    """
    Context manager for Snowflake connections
    
    Usage:
        with snowflake_session() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT 1")
    """
    conn = get_snowflake_connection()
    try:
        yield conn
    finally:
        conn.close()


def execute_query(query: str, params: tuple = None):
    """
    Execute a query and return results
    
    Args:
        query: SQL query string
        params: Optional query parameters
        
    Returns:
        list: Query results as list of tuples
    """
    with snowflake_session() as conn:
        cursor = conn.cursor()
        # Ensure warehouse is set
        cursor.execute(f"USE WAREHOUSE {settings.snowflake_warehouse}")
        
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        results = cursor.fetchall()
        cursor.close()
        return results


def execute_file(filepath: str):
    """
    Execute SQL commands from a file
    
    Args:
        filepath: Path to SQL file
    """
    with open(filepath, 'r') as f:
        sql_content = f.read()
    
    with snowflake_session() as conn:
        cursor = conn.cursor()
        
        # Remove comments and split by semicolon
        lines = []
        for line in sql_content.split('\n'):
            # Skip comment lines
            if not line.strip().startswith('--'):
                lines.append(line)
        
        cleaned_sql = '\n'.join(lines)
        statements = [s.strip() for s in cleaned_sql.split(';') if s.strip() and not s.strip().startswith('--')]
        
        executed = 0
        for statement in statements:
            if statement and len(statement) > 5:  # Skip empty or very short statements
                print(f"Executing: {statement[:60].replace(chr(10), ' ')}...")
                try:
                    cursor.execute(statement)
                    executed += 1
                except Exception as e:
                    print(f"Error executing statement: {e}")
                    print(f"Statement was: {statement[:200]}")
                    raise
        
        cursor.close()
    
    print(f"✅ Executed {executed} statements from {filepath}")

def execute_non_query(query: str, params: tuple = None):
    """
    Execute INSERT/UPDATE/DELETE statement and return affected row count.

    Args:
        query: SQL statement string
        params: Optional query parameters

    Returns:
        int: Affected rows count when available, else 0
    """
    with snowflake_session() as conn:
        cursor = conn.cursor()
        cursor.execute(f"USE WAREHOUSE {settings.snowflake_warehouse}")
        if params:
            cursor.execute(query, params)
        else:
            cursor.execute(query)
        rowcount = int(cursor.rowcount) if cursor.rowcount is not None else 0
        conn.commit()
        cursor.close()
        return rowcount
