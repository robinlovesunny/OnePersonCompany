"""AI Agents package with factory method."""
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Agent, Department
from app.agents.base import BaseAgent
from app.agents.ceo_agent import CEOAgent
from app.agents.finance_agent import FinanceAgent
from app.agents.engineering_agent import EngineeringAgent

__all__ = [
    "BaseAgent",
    "CEOAgent",
    "FinanceAgent",
    "EngineeringAgent",
    "get_agent",
]

# Department code to Agent class mapping
AGENT_CLASS_MAP = {
    "ceo": CEOAgent,
    "finance": FinanceAgent,
    "engineering": EngineeringAgent,
}


async def get_agent(agent_id: uuid.UUID, db_session: AsyncSession) -> BaseAgent:
    """
    Factory method to get the appropriate agent instance.
    
    Args:
        agent_id: UUID of the agent
        db_session: Database session
        
    Returns:
        Appropriate Agent subclass instance based on department code
        
    Raises:
        ValueError: If agent not found
    """
    # Query agent with department to get department code
    query = (
        select(Agent)
        .options(selectinload(Agent.department))
        .where(Agent.id == agent_id)
    )
    
    result = await db_session.execute(query)
    agent = result.scalar_one_or_none()
    
    if not agent:
        raise ValueError(f"Agent not found: {agent_id}")
    
    # Get department code
    dept_code = agent.department.code if agent.department else None
    
    # Get appropriate agent class
    agent_class = AGENT_CLASS_MAP.get(dept_code, BaseAgent)
    
    return agent_class(agent_id, db_session)

