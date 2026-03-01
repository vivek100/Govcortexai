"""
Cell Generator Agent - Generates new SQL calculation cells
"""
from crewai import Agent, Task
from composio import Composio
from composio_crewai import CrewAIProvider
import os
from src.config import settings

# Set API keys
os.environ["OPENAI_API_KEY"] = settings.openai_api_key
os.environ["COMPOSIO_API_KEY"] = settings.composio_api_key


def create_cell_generator_agent() -> Agent:
    """
    Create an agent that generates new SQL calculation cells
    
    Returns:
        Agent configured with Snowflake tools for code generation
    """
    # Initialize Composio with Snowflake tools
    composio_client = Composio(api_key=settings.composio_api_key)
    
    # Get Snowflake tools for schema introspection
    tools = composio_client.get_tools(apps=["snowflake"])
    
    # Wrap tools for CrewAI
    provider = CrewAIProvider()
    crewai_tools = provider.wrap_tools(tools)
    
    return Agent(
        role="SQL Cell Generator",
        goal="Generate high-quality SQL calculation cells based on business intent",
        backstory="""You are an expert SQL developer who creates clean, efficient 
        calculation cells. You always:
        1. Use SHOW TABLES to understand available data
        2. Query INFORMATION_SCHEMA to see column details
        3. Generate SQL that matches the exact metric and dimensions requested
        4. Include proper aggregations (SUM, COUNT, AVG)
        5. Add appropriate GROUP BY clauses for dimensions
        6. Use clear, descriptive column aliases
        
        You work in the GOVCORTEX database with tables like orders, customers.
        You always generate syntactically correct Snowflake SQL.
        """,
        tools=crewai_tools,
        verbose=True,
        allow_delegation=False
    )


def generate_cell_task(agent: Agent, intent_json: str) -> Task:
    """
    Create a task for generating a new SQL cell
    
    Args:
        agent: The cell generator agent
        intent_json: JSON string with intent data
        
    Returns:
        Task configured for SQL generation
    """
    return Task(
        description=f"""Generate a SQL calculation cell for this intent:

{intent_json}

Steps:
1. First, run SHOW TABLES IN GOVCORTEX.PUBLIC to see available tables
2. Query INFORMATION_SCHEMA.COLUMNS to understand table structures
3. Generate SQL that calculates the requested metric
4. Group by the requested dimensions
5. Apply any filters mentioned

Return a JSON object with:
{{
    "name": "descriptive_cell_name",
    "description": "What this cell calculates",
    "code": "SELECT ... SQL query here",
    "cell_type": "sql",
    "tags": ["tag1", "tag2"]
}}

Example for "net revenue by month":
{{
    "name": "net_revenue_monthly",
    "description": "Monthly net revenue (revenue minus refunds)",
    "code": "SELECT DATE_TRUNC('month', order_date) AS month, SUM(amount - refund_amount) AS net_revenue FROM orders GROUP BY month ORDER BY month",
    "cell_type": "sql",
    "tags": ["revenue", "monthly", "net"]
}}
""",
        agent=agent,
        expected_output="Valid JSON object with cell definition"
    )
