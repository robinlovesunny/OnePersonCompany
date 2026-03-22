"""Agent-related schemas."""
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class AgentOut(BaseModel):
    """Agent full information."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    department_id: str
    name: str
    codename: str
    personality_traits: dict | None = None
    avatar_config: dict | None = None
    model_config_data: dict | None = None
    skills: list[Any] = []
    memory_config: dict = {}
    is_active: bool
    created_at: datetime
    updated_at: datetime


class ChatRequest(BaseModel):
    """Chat request to an agent."""
    content: str = Field(..., min_length=1)
    context: dict | None = None  # {"department_id": "...", "task_id": "..."}


class ChatResponse(BaseModel):
    """Chat response from an agent."""
    message_id: str
    content: str
    agent_id: str
    agent_name: str
    timestamp: datetime
    metadata: dict = {}


class MemoryOut(BaseModel):
    """Agent memory output."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    agent_id: str
    memory_type: str
    category: str | None = None
    content: str
    importance: float
    access_count: int
    last_accessed_at: datetime | None = None
    expires_at: datetime | None = None
    created_at: datetime
