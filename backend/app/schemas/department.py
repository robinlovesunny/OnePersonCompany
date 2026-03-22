"""Department-related schemas."""
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class AgentBrief(BaseModel):
    """Brief agent info for department list."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    name: str
    codename: str
    avatar_config: dict | None = None


class DepartmentOut(BaseModel):
    """Department basic information."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    name: str
    code: str
    description: str | None = None
    icon_url: str | None = None
    is_active: bool
    created_at: datetime
    agents: list[AgentBrief] = []


class AgentDetail(BaseModel):
    """Full agent info for department detail."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    name: str
    codename: str
    personality_traits: dict | None = None
    avatar_config: dict | None = None
    skills: list[Any] = []
    is_active: bool
    created_at: datetime


class DepartmentDetail(BaseModel):
    """Department with full agent information."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    name: str
    code: str
    description: str | None = None
    icon_url: str | None = None
    config: dict = {}
    is_active: bool
    created_at: datetime
    agents: list[AgentDetail] = []


class DepartmentStats(BaseModel):
    """Department statistics."""
    total_tasks: int = 0
    pending_tasks: int = 0
    in_progress_tasks: int = 0
    completed_tasks: int = 0
    recent_activity: str | None = None
    status: str = "normal"  # 'normal' | 'warning' | 'danger'
