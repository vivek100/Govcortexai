"""
Cell Search Agent - Searches for approved cells matching the intent
"""
from crewai import Agent, Task
from composio import Composio
from composio_crewai import CrewAIProvider
import os
from src.config import settings

# Set API keys
os.environ["OPENAI_API_KEY"] = settings.openai_api_key
os.environ["COMPOSIO_API_KEY"] = settings.composio_api_key


def create_cell_search_agent() -> Agent:
    """
    Create an agent that searches for approved calculation cells
    
    Returns:
        Agent configured with Snowflake tools for searching
    """
    # Initialize Composio with Snowflake tools
    composio_client = Composio(api_key=settings.composio_api_key)
    
    # Get Snowflake execution tools
    tools = composio_client.get_tools(apps=["snowflake"])
    
    # Wrap tools for CrewAI
    provider = CrewAIProvider()
    crewai_tools = provider.wrap_tools(tools)
    
    return Agent(
        role="Cell Library Searcher",
        goal="Find approved calculation cells that match the user's business intent",
        backstory="""You are an expert at searching the cell library for 
        pre-approved calculations. You use Snowflake's Cortex Search to find 
        semantically similar cells based on metric names, descriptions, and tags.
        You only return approved cells, never pending or rejected ones.
        """,
        tools=crewai_tools,
        verbose=True,
        allow_delegation=False
    )


def search_cells_task(agent: Agent, intent_json: str) -> Task:
    """
    Create a task for searching approved cells
    
    Args:
        agent: The cell search agent
        intent_json: JSON string with intent data
        
    Returns:
        Task configured for cell searching
    """
    return Task(
        description=f"""Search for approved cells matching this intent:

{intent_json}

Use the Snowflake tool to query the Cortex Search Service:

SELECT * FROM TABLE(
    cell_search_service!SEARCH(:search_term, 5)
)

Where :search_term should be keywords from the metric and dimensions.

Return a list of cell_ids that match, or empty list if none found.

Example: If metric is "net_revenue" and dimensions include "monthly", 
search for "net revenue monthly"
""",
        agent=agent,
        expected_output="List of matching cell IDs or empty list"
    )
