"""Settings API endpoints."""
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.settings import LLMConfig, LLMConfigUpdate, LLMConfigResponse
from app.schemas.response import ok, error
from app.services import settings_service

router = APIRouter()


@router.get("/llm")
async def get_global_llm_config(db: AsyncSession = Depends(get_db)):
    """Get global LLM configuration (API key masked)."""
    config = await settings_service.get_global_llm_config(db)
    return ok(config)


@router.put("/llm")
async def update_global_llm_config(
    data: LLMConfigUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update global LLM configuration."""
    result = await settings_service.update_global_llm_config(db, data.model_dump())
    if result is None:
        raise HTTPException(status_code=500, detail="Failed to update configuration")
    return ok(result)


@router.get("/llm/{department_id}")
async def get_department_llm_config(
    department_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get department-level LLM configuration."""
    try:
        dept_uuid = uuid.UUID(department_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid department ID")
    
    result = await settings_service.get_department_llm_config(db, dept_uuid)
    if result is None:
        raise HTTPException(status_code=404, detail="Department not found")
    
    return ok(result)


@router.put("/llm/{department_id}")
async def update_department_llm_config(
    department_id: str,
    data: LLMConfigUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update department-level LLM configuration."""
    try:
        dept_uuid = uuid.UUID(department_id)
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid department ID")
    
    result = await settings_service.update_department_llm_config(
        db, dept_uuid, data.model_dump()
    )
    if result is None:
        raise HTTPException(status_code=404, detail="Department or agent not found")
    
    return ok(result)
