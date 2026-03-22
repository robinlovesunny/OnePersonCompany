"""Message API endpoints."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.message import MessageOut
from app.schemas.response import ok, error, paginated
from app.services import message_service

router = APIRouter()


def _serialize_message(msg) -> dict:
    """Convert message to dict with string UUIDs."""
    return {
        "id": str(msg.id),
        "company_id": str(msg.company_id),
        "sender_type": msg.sender_type,
        "agent_id": str(msg.agent_id) if msg.agent_id else None,
        "department_id": str(msg.department_id) if msg.department_id else None,
        "department_name": msg.department.name if msg.department else None,
        "content": msg.content,
        "message_type": msg.message_type,
        "attachments": msg.attachments,
        "is_read": msg.is_read,
        "created_at": msg.created_at,
    }


@router.get("")
async def list_messages(
    department_id: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get paginated messages with optional department filter."""
    messages, total = await message_service.get_messages(
        db, department_id, page, page_size
    )
    
    items = [_serialize_message(msg) for msg in messages]
    return paginated(items, total, page, page_size)
