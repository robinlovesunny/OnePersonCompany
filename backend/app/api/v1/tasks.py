"""Task API endpoints."""
import uuid

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.task import (
    TaskCreate, TaskUpdate, TaskAssign, TaskOut, TaskDetail,
    CommentCreate, CommentOut, SubtaskCreate, SubtaskUpdate, SubtaskOut
)
from app.schemas.response import ok, error, paginated
from app.services import task_service

router = APIRouter()


def _serialize_task(task) -> dict:
    """Convert task to dict with string UUIDs."""
    return {
        "id": str(task.id),
        "company_id": str(task.company_id),
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "priority": task.priority,
        "assignee_type": task.assignee_type,
        "assignee_id": str(task.assignee_id) if task.assignee_id else None,
        "parent_task_id": str(task.parent_task_id) if task.parent_task_id else None,
        "due_date": task.due_date,
        "estimated_hours": float(task.estimated_hours) if task.estimated_hours else None,
        "actual_hours": float(task.actual_hours) if task.actual_hours else None,
        "completed_at": task.completed_at,
        "created_at": task.created_at,
        "updated_at": task.updated_at,
    }


def _serialize_comment(comment) -> dict:
    """Convert comment to dict."""
    return {
        "id": str(comment.id),
        "task_id": str(comment.task_id),
        "author_type": comment.author_type,
        "agent_id": str(comment.agent_id) if comment.agent_id else None,
        "content": comment.content,
        "attachments": comment.attachments,
        "created_at": comment.created_at,
    }


def _serialize_subtask(subtask) -> dict:
    """Convert subtask to dict."""
    return {
        "id": str(subtask.id),
        "parent_task_id": str(subtask.parent_task_id),
        "title": subtask.title,
        "status": subtask.status,
        "assignee_id": str(subtask.assignee_id) if subtask.assignee_id else None,
        "due_date": subtask.due_date,
        "created_at": subtask.created_at,
        "completed_at": subtask.completed_at,
    }


@router.get("")
async def list_tasks(
    status: str | None = Query(default=None),
    priority: str | None = Query(default=None),
    assignee_id: str | None = Query(default=None),
    assignee_type: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """Get paginated tasks with filters."""
    tasks, total = await task_service.get_tasks(
        db,
        status=status,
        priority=priority,
        assignee_id=assignee_id,
        assignee_type=assignee_type,
        page=page,
        page_size=page_size,
    )
    
    items = [_serialize_task(task) for task in tasks]
    return paginated(items, total, page, page_size)


@router.post("")
async def create_task(
    data: TaskCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a new task."""
    task = await task_service.create_task(db, data.model_dump())
    return ok(_serialize_task(task))


@router.get("/{task_id}")
async def get_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get task details with comments and subtasks."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    task = await task_service.get_task_by_id(db, task_uuid)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    result = _serialize_task(task)
    result["comments"] = [_serialize_comment(c) for c in task.comments]
    result["subtasks"] = [_serialize_subtask(s) for s in task.subtasks]
    
    return ok(result)


@router.put("/{task_id}")
async def update_task(
    task_id: str,
    data: TaskUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a task."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    # Only include non-None fields
    update_data = {k: v for k, v in data.model_dump().items() if v is not None}
    
    task = await task_service.update_task(db, task_uuid, update_data)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return ok(_serialize_task(task))


@router.delete("/{task_id}")
async def delete_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Delete a task and its related data."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    success = await task_service.delete_task(db, task_uuid)
    if not success:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return ok({"deleted": True})


@router.post("/{task_id}/assign")
async def assign_task(
    task_id: str,
    data: TaskAssign,
    db: AsyncSession = Depends(get_db),
):
    """Assign a task to an agent or department."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    task = await task_service.assign_task(
        db, task_uuid, data.assignee_type, data.assignee_id
    )
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return ok(_serialize_task(task))


@router.post("/{task_id}/complete")
async def complete_task(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Mark a task as completed."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    task = await task_service.complete_task(db, task_uuid)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    return ok(_serialize_task(task))


@router.post("/{task_id}/comments")
async def add_comment(
    task_id: str,
    data: CommentCreate,
    db: AsyncSession = Depends(get_db),
):
    """Add a comment to a task."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    # Verify task exists
    task = await task_service.get_task_by_id(db, task_uuid)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    comment = await task_service.add_comment(db, task_uuid, data.model_dump())
    return ok(_serialize_comment(comment))


@router.get("/{task_id}/subtasks")
async def list_subtasks(
    task_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get subtasks for a task."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    subtasks = await task_service.get_subtasks(db, task_uuid)
    items = [_serialize_subtask(s) for s in subtasks]
    return ok(items)


@router.post("/{task_id}/subtasks")
async def create_subtask(
    task_id: str,
    data: SubtaskCreate,
    db: AsyncSession = Depends(get_db),
):
    """Create a subtask."""
    try:
        task_uuid = uuid.UUID(task_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid task ID")
    
    # Verify task exists
    task = await task_service.get_task_by_id(db, task_uuid)
    if not task:
        raise HTTPException(status_code=404, detail="Task not found")
    
    subtask = await task_service.create_subtask(db, task_uuid, data.model_dump())
    return ok(_serialize_subtask(subtask))


@router.put("/{task_id}/subtasks/{subtask_id}")
async def update_subtask(
    task_id: str,
    subtask_id: str,
    data: SubtaskUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a subtask status."""
    try:
        task_uuid = uuid.UUID(task_id)
        subtask_uuid = uuid.UUID(subtask_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid ID format")
    
    subtask = await task_service.update_subtask(
        db, task_uuid, subtask_uuid, data.model_dump()
    )
    if not subtask:
        raise HTTPException(status_code=404, detail="Subtask not found")
    
    return ok(_serialize_subtask(subtask))
