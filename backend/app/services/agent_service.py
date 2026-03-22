"""Agent service."""
import uuid
from datetime import datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Agent, ChatMessage, AgentMemory

DEFAULT_COMPANY_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def get_agent_by_id(db: AsyncSession, agent_id: uuid.UUID) -> Agent | None:
    """Get agent by ID."""
    result = await db.execute(select(Agent).where(Agent.id == agent_id))
    return result.scalar_one_or_none()


async def chat_with_agent(
    db: AsyncSession,
    agent_id: uuid.UUID,
    content: str,
    context: dict | None = None,
) -> dict | None:
    """
    Chat with an agent using LangChain.
    
    1. Get appropriate agent instance via factory
    2. Call agent.chat() to get LLM response
    3. Messages are saved within the agent.chat() method
    4. Return ChatResponse format
    """
    from app.agents import get_agent
    
    # Verify agent exists first
    agent = await get_agent_by_id(db, agent_id)
    if not agent:
        return None
    
    try:
        # Get appropriate agent instance via factory
        agent_instance = await get_agent(agent_id, db)
        
        # Call agent chat method
        result = await agent_instance.chat(content, context)
        
        return result
        
    except ValueError as e:
        # Agent not found or configuration error
        error_msg = str(e)
        if "not found" in error_msg.lower():
            return None
        
        # For config errors, return error message as response
        # Save user message
        department_id = None
        if context and context.get("department_id"):
            department_id = uuid.UUID(context["department_id"])
        elif agent.department_id:
            department_id = agent.department_id
        
        user_message = ChatMessage(
            company_id=DEFAULT_COMPANY_ID,
            sender_type="user",
            agent_id=None,
            department_id=department_id,
            content=content,
            message_type="text",
        )
        db.add(user_message)
        await db.flush()
        
        # Save error response
        error_reply = "请先在设置中配置 LLM API Key"
        agent_message = ChatMessage(
            company_id=DEFAULT_COMPANY_ID,
            sender_type="agent",
            agent_id=agent_id,
            department_id=department_id,
            content=error_reply,
            message_type="text",
        )
        db.add(agent_message)
        await db.flush()
        await db.refresh(agent_message)
        
        return {
            "message_id": str(agent_message.id),
            "content": error_reply,
            "agent_id": str(agent_id),
            "agent_name": agent.name,
            "timestamp": agent_message.created_at,
            "metadata": {"error": True},
        }
        
    except Exception as e:
        # Unexpected error - still return a friendly message
        error_str = str(e).lower()
        
        department_id = None
        if context and context.get("department_id"):
            department_id = uuid.UUID(context["department_id"])
        elif agent.department_id:
            department_id = agent.department_id
        
        # Save user message
        user_message = ChatMessage(
            company_id=DEFAULT_COMPANY_ID,
            sender_type="user",
            agent_id=None,
            department_id=department_id,
            content=content,
            message_type="text",
        )
        db.add(user_message)
        await db.flush()
        
        # Determine error message
        if "api key" in error_str or "unauthorized" in error_str:
            error_reply = "请先在设置中配置 LLM API Key"
        elif "timeout" in error_str:
            error_reply = "请求超时，请稍后重试"
        elif "connection" in error_str or "network" in error_str:
            error_reply = "网络连接异常，请检查 LLM API 配置"
        else:
            error_reply = "抱歉，我暂时无法回答，请稍后重试"
        
        # Save error response
        agent_message = ChatMessage(
            company_id=DEFAULT_COMPANY_ID,
            sender_type="agent",
            agent_id=agent_id,
            department_id=department_id,
            content=error_reply,
            message_type="text",
        )
        db.add(agent_message)
        await db.flush()
        await db.refresh(agent_message)
        
        return {
            "message_id": str(agent_message.id),
            "content": error_reply,
            "agent_id": str(agent_id),
            "agent_name": agent.name,
            "timestamp": agent_message.created_at,
            "metadata": {"error": True},
        }


async def get_agent_memories(
    db: AsyncSession,
    agent_id: uuid.UUID,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[AgentMemory], int]:
    """Get paginated memories for an agent."""
    from sqlalchemy import func
    
    # Count total
    count_result = await db.execute(
        select(func.count(AgentMemory.id))
        .where(AgentMemory.agent_id == agent_id)
    )
    total = count_result.scalar() or 0
    
    # Get paginated results
    offset = (page - 1) * page_size
    result = await db.execute(
        select(AgentMemory)
        .where(AgentMemory.agent_id == agent_id)
        .order_by(AgentMemory.created_at.desc())
        .offset(offset)
        .limit(page_size)
    )
    memories = list(result.scalars().all())
    
    return memories, total
