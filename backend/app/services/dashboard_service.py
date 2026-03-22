"""Dashboard service."""
import uuid
from datetime import datetime, timedelta

from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Company, Department, Task, ChatMessage

DEFAULT_COMPANY_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def get_dashboard_overview(db: AsyncSession) -> dict:
    """Get complete dashboard overview data."""
    # Get company
    company_result = await db.execute(
        select(Company).where(Company.id == DEFAULT_COMPANY_ID)
    )
    company = company_result.scalar_one_or_none()
    
    # Get departments with agents
    dept_result = await db.execute(
        select(Department)
        .where(Department.company_id == DEFAULT_COMPANY_ID)
        .where(Department.is_active == True)
        .options(selectinload(Department.agents))
        .order_by(Department.created_at)
    )
    departments = dept_result.scalars().all()
    
    # Calculate summary stats
    total_tasks_result = await db.execute(
        select(func.count(Task.id))
        .where(Task.company_id == DEFAULT_COMPANY_ID)
    )
    total_tasks = total_tasks_result.scalar() or 0
    
    pending_tasks_result = await db.execute(
        select(func.count(Task.id))
        .where(Task.company_id == DEFAULT_COMPANY_ID)
        .where(Task.status == "pending")
    )
    pending_tasks = pending_tasks_result.scalar() or 0
    
    # Today's tasks (created today)
    today_start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
    today_tasks_result = await db.execute(
        select(func.count(Task.id))
        .where(Task.company_id == DEFAULT_COMPANY_ID)
        .where(Task.created_at >= today_start)
    )
    today_tasks = today_tasks_result.scalar() or 0
    
    # Unread messages
    unread_result = await db.execute(
        select(func.count(ChatMessage.id))
        .where(ChatMessage.company_id == DEFAULT_COMPANY_ID)
        .where(ChatMessage.is_read == False)
    )
    unread_messages = unread_result.scalar() or 0
    
    # Build department overviews
    department_overviews = []
    for dept in departments:
        # Get agent IDs for this department
        agent_ids = [agent.id for agent in dept.agents]
        
        # Count tasks
        dept_total = 0
        dept_pending = 0
        dept_completed = 0
        
        if agent_ids:
            total_result = await db.execute(
                select(func.count(Task.id))
                .where(Task.assignee_id.in_(agent_ids))
            )
            dept_total = total_result.scalar() or 0
            
            pending_result = await db.execute(
                select(func.count(Task.id))
                .where(Task.assignee_id.in_(agent_ids))
                .where(Task.status == "pending")
            )
            dept_pending = pending_result.scalar() or 0
            
            completed_result = await db.execute(
                select(func.count(Task.id))
                .where(Task.assignee_id.in_(agent_ids))
                .where(Task.status == "completed")
            )
            dept_completed = completed_result.scalar() or 0
        
        # Get recent activity
        recent_msg_result = await db.execute(
            select(ChatMessage)
            .where(ChatMessage.department_id == dept.id)
            .order_by(ChatMessage.created_at.desc())
            .limit(1)
        )
        recent_msg = recent_msg_result.scalar_one_or_none()
        recent_activity = None
        if recent_msg:
            content = recent_msg.content[:50]
            if len(recent_msg.content) > 50:
                content += "..."
            # Get agent name if available
            agent_name = None
            if recent_msg.agent_id:
                for agent in dept.agents:
                    if agent.id == recent_msg.agent_id:
                        agent_name = agent.codename
                        break
            if agent_name:
                recent_activity = f"{agent_name}: {content}"
            else:
                recent_activity = content
        
        # Determine status
        if dept_pending > 5:
            status = "danger"
        elif dept_pending >= 3:
            status = "warning"
        else:
            status = "normal"
        
        # Get first agent for display
        agent_info = None
        if dept.agents:
            first_agent = dept.agents[0]
            agent_info = {
                "id": str(first_agent.id),
                "name": first_agent.name,
                "codename": first_agent.codename,
                "avatar_config": first_agent.avatar_config,
            }
        
        department_overviews.append({
            "id": str(dept.id),
            "name": dept.name,
            "code": dept.code,
            "agent": agent_info,
            "stats": {
                "total_tasks": dept_total,
                "pending_tasks": dept_pending,
                "completed_tasks": dept_completed,
                "status": status,
                "recent_activity": recent_activity,
            },
        })
    
    return {
        "company": {
            "name": company.name if company else "我的公司",
            "industry": company.industry if company else None,
        },
        "departments": department_overviews,
        "summary": {
            "total_tasks": total_tasks,
            "pending_tasks": pending_tasks,
            "today_tasks": today_tasks,
            "unread_messages": unread_messages,
        },
    }
