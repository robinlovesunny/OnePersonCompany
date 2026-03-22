"""Task-related schemas."""
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class TaskCreate(BaseModel):
    """Schema for creating a task."""
    title: str = Field(..., min_length=1, max_length=255)
    description: str | None = None
    priority: str = Field(default="p2", pattern="^p[0-4]$")
    assignee_type: str | None = None
    assignee_id: str | None = None
    due_date: datetime | None = None
    parent_task_id: str | None = None


class TaskUpdate(BaseModel):
    """Schema for updating a task."""
    title: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    status: str | None = None
    priority: str | None = Field(default=None, pattern="^p[0-4]$")
    assignee_type: str | None = None
    assignee_id: str | None = None
    due_date: datetime | None = None


class TaskAssign(BaseModel):
    """Schema for assigning a task."""
    assignee_type: str = Field(..., description="'agent' or 'department'")
    assignee_id: str


class CommentCreate(BaseModel):
    """Schema for creating a comment."""
    content: str = Field(..., min_length=1)
    author_type: str = Field(default="user")
    agent_id: str | None = None


class CommentOut(BaseModel):
    """Schema for comment output."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    task_id: str
    author_type: str
    agent_id: str | None = None
    content: str
    attachments: list[Any] = []
    created_at: datetime


class SubtaskCreate(BaseModel):
    """Schema for creating a subtask."""
    title: str = Field(..., min_length=1, max_length=255)
    assignee_id: str | None = None
    due_date: datetime | None = None


class SubtaskUpdate(BaseModel):
    """Schema for updating a subtask status."""
    status: bool


class SubtaskOut(BaseModel):
    """Schema for subtask output."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    parent_task_id: str
    title: str
    status: bool
    assignee_id: str | None = None
    due_date: datetime | None = None
    created_at: datetime
    completed_at: datetime | None = None


class TaskOut(BaseModel):
    """Schema for task output."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    company_id: str
    title: str
    description: str | None = None
    status: str
    priority: str
    assignee_type: str | None = None
    assignee_id: str | None = None
    parent_task_id: str | None = None
    due_date: datetime | None = None
    estimated_hours: float | None = None
    actual_hours: float | None = None
    completed_at: datetime | None = None
    created_at: datetime
    updated_at: datetime


class TaskDetail(TaskOut):
    """Task with comments and subtasks."""
    comments: list[CommentOut] = []
    subtasks: list[SubtaskOut] = []
