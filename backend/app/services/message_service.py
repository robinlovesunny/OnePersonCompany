"""Message service."""
import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import joinedload

from app.models import ChatMessage

DEFAULT_COMPANY_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def get_messages(
    db: AsyncSession,
    department_id: str | None = None,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[ChatMessage], int]:
    """Get paginated messages with optional department filter."""
    query = select(ChatMessage).options(joinedload(ChatMessage.department)).where(ChatMessage.company_id == DEFAULT_COMPANY_ID)
    count_query = select(func.count(ChatMessage.id)).where(
        ChatMessage.company_id == DEFAULT_COMPANY_ID
    )
    
    if department_id:
        dept_uuid = uuid.UUID(department_id)
        query = query.where(ChatMessage.department_id == dept_uuid)
        count_query = count_query.where(ChatMessage.department_id == dept_uuid)
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Get paginated results (ascending order for chat history)
    offset = (page - 1) * page_size
    query = query.order_by(ChatMessage.created_at.asc()).offset(offset).limit(page_size)
    result = await db.execute(query)
    messages = list(result.scalars().all())
    
    return messages, total


async def get_department_messages(
    db: AsyncSession,
    department_id: uuid.UUID,
    page: int = 1,
    page_size: int = 50,
) -> tuple[list[ChatMessage], int]:
    """Get paginated messages for a specific department."""
    return await get_messages(db, str(department_id), page, page_size)
