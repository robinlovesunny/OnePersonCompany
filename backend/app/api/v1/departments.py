"""Department API endpoints."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.department import DepartmentOut, DepartmentDetail, DepartmentStats, AgentBrief
from app.schemas.message import MessageOut
from app.schemas.response import ok, error, paginated
from app.services import department_service, message_service

router = APIRouter()


def _serialize_department(dept) -> dict:
    """Convert department to dict with string UUIDs."""
    agents = []
    for agent in dept.agents:
        agents.append({
            "id": str(agent.id),
            "name": agent.name,
            "codename": agent.codename,
            "avatar_config": agent.avatar_config,
        })
    
    return {
        "id": str(dept.id),
        "name": dept.name,
        "code": dept.code,
        "description": dept.description,
        "icon_url": dept.icon_url,
        "is_active": dept.is_active,
        "created_at": dept.created_at,
        "agents": agents,
    }


def _serialize_department_detail(dept) -> dict:
    """Convert department to detailed dict."""
    agents = []
    for agent in dept.agents:
        agents.append({
            "id": str(agent.id),
            "name": agent.name,
            "codename": agent.codename,
            "personality_traits": agent.personality_traits,
            "avatar_config": agent.avatar_config,
            "skills": agent.skills,
            "is_active": agent.is_active,
            "created_at": agent.created_at,
        })
    
    return {
        "id": str(dept.id),
        "name": dept.name,
        "code": dept.code,
        "description": dept.description,
        "icon_url": dept.icon_url,
        "config": dept.config,
        "is_active": dept.is_active,
        "created_at": dept.created_at,
        "agents": agents,
    }


@router.get("")
async def list_departments(db: AsyncSession = Depends(get_db)):
    """Get all active departments with their agents."""
    departments = await department_service.get_all_departments(db)
    data = [_serialize_department(dept) for dept in departments]
    return ok(data)


@router.get("/{department_id}")
async def get_department(
    department_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get department details by ID."""
    try:
        dept_uuid = uuid.UUID(department_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid department ID")
    
    department = await department_service.get_department_by_id(db, dept_uuid)
    if not department:
        raise HTTPException(status_code=404, detail="Department not found")
    
    return ok(_serialize_department_detail(department))


@router.get("/{department_id}/stats")
async def get_department_stats(
    department_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get aggregated statistics for a department."""
    try:
        dept_uuid = uuid.UUID(department_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid department ID")
    
    stats = await department_service.get_department_stats(db, dept_uuid)
    if stats is None:
        raise HTTPException(status_code=404, detail="Department not found")
    
    return ok(stats)


@router.get("/{department_id}/messages")
async def get_department_messages(
    department_id: str,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=50, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get message history for a department."""
    try:
        dept_uuid = uuid.UUID(department_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid department ID")
    
    messages, total = await message_service.get_department_messages(
        db, dept_uuid, page, page_size
    )
    
    items = []
    for msg in messages:
        items.append({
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
        })
    
    return paginated(items, total, page, page_size)
