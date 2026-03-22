"""Message-related schemas."""
from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict


class MessageOut(BaseModel):
    """Chat message output."""
    model_config = ConfigDict(from_attributes=True)
    
    id: str
    company_id: str
    sender_type: str
    agent_id: str | None = None
    department_id: str | None = None
    department_name: str | None = None
    content: str
    message_type: str
    attachments: list[Any] = []
    is_read: bool
    created_at: datetime
