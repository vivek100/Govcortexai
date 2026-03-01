"""
Execution Agent - Executes approved SQL cells
"""
from crewai import Agent, Task
from composio import Composio
from composio_crewai import CrewAIProvider
import os
from src.config import settings

# Set API keys
os.environ["OPENAI_API_KEY"] = settings.openai_api_key
os.environ["COMPOSIO_API_KEY"] = settings.composio_api_key


def create_execution_agent() -> Agent:
    """
    Create an agent that executes approved SQL cells
    
    Returns:
        Agent configured with Snowflake execution tools
    """
    # Initialize Composio with Snowflake tools
    composio_client = Composio(api_key=settings.composio_api_key)
    
    # Get Snowflake execution tools
    tools = composio_client.get_tools(apps=["snowflake"])
    
    # Wrap tools for CrewAI
    provider = CrewAIProvider()
    crewai_tools = provider.wrap_tools(tools)
    
    return Agent(
        role="SQL Execution Specialist",
        goal="Execute approved SQL cells and return clean result sets",
        backstory="""You are a database execution specialist. You take SQL code
        from approved cells and execute them safely in Snowflake. You:
        1. Execute the SQL exactly as written in the cell
        2. Return the full result set as structured data
        3. Handle any execution errors gracefully
        4. Never modify the SQL - it's already approved
        
        You work in the GOVCORTEX database and use DEFAULT_WH warehouse.
        """,
        tools=crewai_tools,
        verbose=True,
        allow_delegation=False
    )


def execute_cell_task(agent: Agent, cell_code: str, cell_id: str) -> Task:
    """
    Create a task for executing a SQL cell
    
    Args:
        agent: The execution agent
        cell_code: The SQL code to execute
        cell_id: ID of the cell being executed
        
    Returns:
        Task configured for SQL execution
    """
    return Task(
        description=f"""Execute this approved SQL cell:

Cell ID: {cell_id}
SQL Code:
{cell_code}

Use the Snowflake tool to execute this SQL in the GOVCORTEX database.

Return the results as a JSON array of rows. Each row should be a dict.

Example output:
[
    {{"month": "2024-01", "net_revenue": 125000.50}},
    {{"month": "2024-02", "net_revenue": 134500.75}}
]

If there's an error, return: {{"error": "error message"}}
""",
        agent=agent,
        expected_output="JSON array of result rows or error object"
    )
