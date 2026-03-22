"""Agent API endpoints."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.agent import AgentOut, ChatRequest, ChatResponse, MemoryOut
from app.schemas.response import ok, error, paginated
from app.services import agent_service

router = APIRouter()


def _serialize_agent(agent) -> dict:
    """Convert agent to dict with string UUIDs."""
    return {
        "id": str(agent.id),
        "department_id": str(agent.department_id),
        "name": agent.name,
        "codename": agent.codename,
        "personality_traits": agent.personality_traits,
        "avatar_config": agent.avatar_config,
        "model_config_data": agent.model_config_data,
        "skills": agent.skills,
        "memory_config": agent.memory_config,
        "is_active": agent.is_active,
        "created_at": agent.created_at,
        "updated_at": agent.updated_at,
    }


def _serialize_memory(memory) -> dict:
    """Convert memory to dict."""
    return {
        "id": str(memory.id),
        "agent_id": str(memory.agent_id),
        "memory_type": memory.memory_type,
        "category": memory.category,
        "content": memory.content,
        "importance": float(memory.importance),
        "access_count": memory.access_count,
        "last_accessed_at": memory.last_accessed_at,
        "expires_at": memory.expires_at,
        "created_at": memory.created_at,
    }


@router.get("/{agent_id}")
async def get_agent(
    agent_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get agent details by ID."""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid agent ID")
    
    agent = await agent_service.get_agent_by_id(db, agent_uuid)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    return ok(_serialize_agent(agent))


@router.post("/{agent_id}/chat")
async def chat_with_agent(
    agent_id: str,
    data: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Chat with an agent (MVP placeholder implementation).
    
    Saves user message and returns a placeholder agent response.
    """
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid agent ID")
    
    result = await agent_service.chat_with_agent(
        db, agent_uuid, data.content, data.context
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    return ok(result)


@router.get("/{agent_id}/memory")
async def get_agent_memory(
    agent_id: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get agent's memory list (paginated)."""
    try:
        agent_uuid = uuid.UUID(agent_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid agent ID")
    
    # Verify agent exists
    agent = await agent_service.get_agent_by_id(db, agent_uuid)
    if not agent:
        raise HTTPException(status_code=404, detail="Agent not found")
    
    memories, total = await agent_service.get_agent_memories(
        db, agent_uuid, page, page_size
    )
    
    items = [_serialize_memory(m) for m in memories]
    return paginated(items, total, page, page_size)
