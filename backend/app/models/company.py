"""Company model."""
from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseModel

if TYPE_CHECKING:
    from app.models.department import Department
    from app.models.message import ChatMessage
    from app.models.task import Task


class Company(BaseModel):
    """Company model representing a one-person company."""

    __tablename__ = "companies"

    name: Mapped[str] = mapped_column(
        String(255), nullable=False, default="我的公司"
    )
    industry: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    logo_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    settings: Mapped[dict] = mapped_column(
        JSONB, nullable=False, default=dict, server_default="{}"
    )
    llm_config: Mapped[dict] = mapped_column(
        JSONB,
        nullable=False,
        default=lambda: {
            "api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1",
            "model": "qwen-plus",
        },
        server_default='{"api_base": "https://dashscope.aliyuncs.com/compatible-mode/v1", "model": "qwen-plus"}',
    )

    # Relationships
    departments: Mapped[list["Department"]] = relationship(
        "Department", back_populates="company", cascade="all, delete-orphan"
    )
    tasks: Mapped[list["Task"]] = relationship(
        "Task", back_populates="company", cascade="all, delete-orphan"
    )
    messages: Mapped[list["ChatMessage"]] = relationship(
        "ChatMessage", back_populates="company", cascade="all, delete-orphan"
    )
