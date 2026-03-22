"""Task service."""
import uuid
from datetime import datetime

from sqlalchemy import select, func, delete
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Task, TaskComment, Subtask

DEFAULT_COMPANY_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def get_tasks(
    db: AsyncSession,
    status: str | None = None,
    priority: str | None = None,
    assignee_id: str | None = None,
    assignee_type: str | None = None,
    page: int = 1,
    page_size: int = 20,
) -> tuple[list[Task], int]:
    """Get paginated tasks with filters."""
    query = select(Task).where(Task.company_id == DEFAULT_COMPANY_ID)
    count_query = select(func.count(Task.id)).where(Task.company_id == DEFAULT_COMPANY_ID)
    
    if status:
        query = query.where(Task.status == status)
        count_query = count_query.where(Task.status == status)
    if priority:
        query = query.where(Task.priority == priority)
        count_query = count_query.where(Task.priority == priority)
    if assignee_id:
        query = query.where(Task.assignee_id == uuid.UUID(assignee_id))
        count_query = count_query.where(Task.assignee_id == uuid.UUID(assignee_id))
    if assignee_type:
        query = query.where(Task.assignee_type == assignee_type)
        count_query = count_query.where(Task.assignee_type == assignee_type)
    
    # Get total count
    total_result = await db.execute(count_query)
    total = total_result.scalar() or 0
    
    # Get paginated results
    offset = (page - 1) * page_size
    query = query.order_by(Task.created_at.desc()).offset(offset).limit(page_size)
    result = await db.execute(query)
    tasks = list(result.scalars().all())
    
    return tasks, total


async def create_task(db: AsyncSession, data: dict) -> Task:
    """Create a new task."""
    task = Task(
        company_id=DEFAULT_COMPANY_ID,
        title=data["title"],
        description=data.get("description"),
        priority=data.get("priority", "p2"),
        assignee_type=data.get("assignee_type"),
        assignee_id=uuid.UUID(data["assignee_id"]) if data.get("assignee_id") else None,
        due_date=data.get("due_date"),
        parent_task_id=uuid.UUID(data["parent_task_id"]) if data.get("parent_task_id") else None,
    )
    db.add(task)
    await db.flush()
    await db.refresh(task)
    return task


async def get_task_by_id(db: AsyncSession, task_id: uuid.UUID) -> Task | None:
    """Get task by ID with comments and subtasks."""
    result = await db.execute(
        select(Task)
        .where(Task.id == task_id)
        .options(
            selectinload(Task.comments),
            selectinload(Task.subtasks),
        )
    )
    return result.scalar_one_or_none()


async def update_task(db: AsyncSession, task_id: uuid.UUID, data: dict) -> Task | None:
    """Update a task."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        return None
    
    for key, value in data.items():
        if value is not None:
            if key == "assignee_id" and value:
                value = uuid.UUID(value)
            setattr(task, key, value)
    
    # If status changed to completed, set completed_at
    if data.get("status") == "completed" and not task.completed_at:
        task.completed_at = datetime.utcnow()
    
    await db.flush()
    await db.refresh(task)
    return task


async def delete_task(db: AsyncSession, task_id: uuid.UUID) -> bool:
    """Delete a task and its related data."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        return False
    
    # Delete comments and subtasks (cascade should handle this, but be explicit)
    await db.execute(delete(TaskComment).where(TaskComment.task_id == task_id))
    await db.execute(delete(Subtask).where(Subtask.parent_task_id == task_id))
    await db.delete(task)
    await db.flush()
    return True


async def assign_task(
    db: AsyncSession, task_id: uuid.UUID, assignee_type: str, assignee_id: str
) -> Task | None:
    """Assign a task to an agent or department."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        return None
    
    task.assignee_type = assignee_type
    task.assignee_id = uuid.UUID(assignee_id)
    
    # Auto change status to in_progress if pending
    if task.status == "pending":
        task.status = "in_progress"
    
    await db.flush()
    await db.refresh(task)
    return task


async def complete_task(db: AsyncSession, task_id: uuid.UUID) -> Task | None:
    """Mark a task as completed."""
    result = await db.execute(select(Task).where(Task.id == task_id))
    task = result.scalar_one_or_none()
    if not task:
        return None
    
    task.status = "completed"
    task.completed_at = datetime.utcnow()
    
    await db.flush()
    await db.refresh(task)
    return task


async def add_comment(db: AsyncSession, task_id: uuid.UUID, data: dict) -> TaskComment:
    """Add a comment to a task."""
    comment = TaskComment(
        task_id=task_id,
        author_type=data.get("author_type", "user"),
        agent_id=uuid.UUID(data["agent_id"]) if data.get("agent_id") else None,
        content=data["content"],
    )
    db.add(comment)
    await db.flush()
    await db.refresh(comment)
    return comment


async def get_subtasks(db: AsyncSession, task_id: uuid.UUID) -> list[Subtask]:
    """Get subtasks for a task."""
    result = await db.execute(
        select(Subtask)
        .where(Subtask.parent_task_id == task_id)
        .order_by(Subtask.created_at)
    )
    return list(result.scalars().all())


async def create_subtask(db: AsyncSession, task_id: uuid.UUID, data: dict) -> Subtask:
    """Create a subtask."""
    subtask = Subtask(
        parent_task_id=task_id,
        title=data["title"],
        assignee_id=uuid.UUID(data["assignee_id"]) if data.get("assignee_id") else None,
        due_date=data.get("due_date"),
    )
    db.add(subtask)
    await db.flush()
    await db.refresh(subtask)
    return subtask


async def update_subtask(
    db: AsyncSession, task_id: uuid.UUID, subtask_id: uuid.UUID, data: dict
) -> Subtask | None:
    """Update a subtask."""
    result = await db.execute(
        select(Subtask)
        .where(Subtask.id == subtask_id)
        .where(Subtask.parent_task_id == task_id)
    )
    subtask = result.scalar_one_or_none()
    if not subtask:
        return None
    
    if "status" in data:
        subtask.status = data["status"]
        if data["status"] and not subtask.completed_at:
            subtask.completed_at = datetime.utcnow()
        elif not data["status"]:
            subtask.completed_at = None
    
    await db.flush()
    await db.refresh(subtask)
    return subtask
