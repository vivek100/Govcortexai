"""
Intent Agent - Parses natural language questions into structured intent
"""
from crewai import Agent, Task
from src.config import settings
import os

# Set OpenAI API key for CrewAI
os.environ["OPENAI_API_KEY"] = settings.openai_api_key


def create_intent_agent() -> Agent:
    """
    Create an agent that parses business questions into structured intent
    
    Returns:
        Agent configured for intent parsing
    """
    return Agent(
        role="Business Question Analyst",
        goal="Parse natural language business questions into structured JSON intent",
        backstory="""You are an expert at understanding business questions and 
        extracting the core metrics, dimensions, and filters being requested.
        You always output valid JSON with these fields:
        - metric: the main metric (e.g., 'revenue', 'customer_count')
        - dimensions: list of grouping dimensions (e.g., ['month', 'region'])
        - filters: optional filters as dict
        - time_range: optional time period
        - raw_question: the original question
        """,
        verbose=True,
        allow_delegation=False
    )


def parse_intent_task(agent: Agent, question: str) -> Task:
    """
    Create a task for parsing user intent
    
    Args:
        agent: The intent agent
        question: User's business question
        
    Returns:
        Task configured for intent parsing
    """
    return Task(
        description=f"""Parse this business question into structured JSON:

Question: "{question}"

Extract:
1. metric - the main metric being asked about
2. dimensions - what dimensions to group by
3. filters - any filtering conditions
4. time_range - any time period mentioned
5. raw_question - the original question

Return ONLY valid JSON with these fields. No explanation, just JSON.

Example output:
{{
    "metric": "net_revenue",
    "dimensions": ["month", "region"],
    "filters": {{}},
    "time_range": null,
    "raw_question": "{question}"
}}
""",
        agent=agent,
        expected_output="Valid JSON object with intent fields"
    )
