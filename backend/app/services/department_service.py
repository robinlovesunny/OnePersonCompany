"""Department service."""
import uuid

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Department, Agent, Task, ChatMessage

DEFAULT_COMPANY_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def get_all_departments(db: AsyncSession) -> list[Department]:
    """Get all active departments with their agents."""
    result = await db.execute(
        select(Department)
        .where(Department.is_active == True)
        .where(Department.company_id == DEFAULT_COMPANY_ID)
        .options(selectinload(Department.agents))
        .order_by(Department.created_at)
    )
    return list(result.scalars().all())


async def get_department_by_id(
    db: AsyncSession, department_id: uuid.UUID
) -> Department | None:
    """Get department by ID with full agent details."""
    result = await db.execute(
        select(Department)
        .where(Department.id == department_id)
        .options(selectinload(Department.agents))
    )
    return result.scalar_one_or_none()


async def get_department_stats(
    db: AsyncSession, department_id: uuid.UUID
) -> dict:
    """Get aggregated statistics for a department."""
    # Get department to find agent IDs
    dept_result = await db.execute(
        select(Department)
        .where(Department.id == department_id)
        .options(selectinload(Department.agents))
    )
    department = dept_result.scalar_one_or_none()
    if not department:
        return None
    
    agent_ids = [agent.id for agent in department.agents]
    
    # Count tasks by status assigned to this department's agents
    total_tasks = 0
    pending_tasks = 0
    in_progress_tasks = 0
    completed_tasks = 0
    
    if agent_ids:
        # Total tasks
        total_result = await db.execute(
            select(func.count(Task.id))
            .where(Task.assignee_id.in_(agent_ids))
        )
        total_tasks = total_result.scalar() or 0
        
        # Pending tasks
        pending_result = await db.execute(
            select(func.count(Task.id))
            .where(Task.assignee_id.in_(agent_ids))
            .where(Task.status == "pending")
        )
        pending_tasks = pending_result.scalar() or 0
        
        # In progress tasks
        in_progress_result = await db.execute(
            select(func.count(Task.id))
            .where(Task.assignee_id.in_(agent_ids))
            .where(Task.status == "in_progress")
        )
        in_progress_tasks = in_progress_result.scalar() or 0
        
        # Completed tasks
        completed_result = await db.execute(
            select(func.count(Task.id))
            .where(Task.assignee_id.in_(agent_ids))
            .where(Task.status == "completed")
        )
        completed_tasks = completed_result.scalar() or 0
    
    # Get recent activity (latest message in this department)
    recent_msg_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.department_id == department_id)
        .order_by(ChatMessage.created_at.desc())
        .limit(1)
    )
    recent_msg = recent_msg_result.scalar_one_or_none()
    recent_activity = None
    if recent_msg:
        # Truncate content for display
        content = recent_msg.content[:50]
        if len(recent_msg.content) > 50:
            content += "..."
        recent_activity = content
    
    # Determine status
    if pending_tasks > 5:
        status = "danger"
    elif pending_tasks >= 3:
        status = "warning"
    else:
        status = "normal"
    
    return {
        "total_tasks": total_tasks,
        "pending_tasks": pending_tasks,
        "in_progress_tasks": in_progress_tasks,
        "completed_tasks": completed_tasks,
        "recent_activity": recent_activity,
        "status": status,
    }
