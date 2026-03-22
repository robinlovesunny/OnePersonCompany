"""Dashboard API endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.schemas.response import ok
from app.services import dashboard_service

router = APIRouter()


@router.get("/overview")
async def get_dashboard_overview(db: AsyncSession = Depends(get_db)):
    """Get complete dashboard overview data."""
    overview = await dashboard_service.get_dashboard_overview(db)
    return ok(overview)
