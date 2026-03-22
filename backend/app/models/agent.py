"""Agent model."""
import uuid
from typing import TYPE_CHECKING, Optional

from sqlalchemy import Boolean, ForeignKey, String
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.memory import AgentMemory
    from app.models.message import ChatMessage
    from app.models.task import TaskComment


class Agent(BaseModel):
    """Agent model representing an AI agent within a department."""

    __tablename__ = "agents"

    department_id: Mapped[uuid.UUID] = mapped_column(
        UUID(as_uuid=True),
        ForeignKey("departments.id", ondelete="CASCADE"),
        nullable=False,
    )
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    codename: Mapped[str] = mapped_column(String(50), nullable=False)
    personality_traits: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    avatar_config: Mapped[Optional[dict]] = mapped_column(JSONB, nullable=True)
    model_config_data: Mapped[Optional[dict]] = mapped_column(
        "model_config", JSONB, nullable=True
    )
    skills: Mapped[list] = mapped_column(
        JSONB, nullable=False, default=list, server_default="[]"
    )
    memory_config: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default="{}"
    )
    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, default=True, server_default="true"
    )

    # Relationships
    department: Mapped["Department"] = relationship(
        "Department", back_populates="agents"
    )
    memories: Mapped[list["AgentMemory"]] = relationship(
        "AgentMemory", back_populates="agent", cascade="all, delete-orphan"
    )
    messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage", back_populates="agent"
    )
    comments: Mapped[list["TaskComment"]] = relationship(
        "TaskComment", back_populates="agent"
    )
