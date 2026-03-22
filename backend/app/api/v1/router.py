from fastapi import APIRouter

from app.api.v1 import departments, tasks, agents, settings, messages, dashboard

api_router = APIRouter(prefix="/v1")

# Register all routers
api_router.include_router(departments.router, prefix="/departments", tags=["Departments"])
api_router.include_router(tasks.router, prefix="/tasks", tags=["Tasks"])
api_router.include_router(agents.router, prefix="/agents", tags=["Agents"])
api_router.include_router(settings.router, prefix="/settings", tags=["Settings"])
api_router.include_router(messages.router, prefix="/messages", tags=["Messages"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["Dashboard"])


@api_router.get("/")
async def root():
    """API v1 root endpoint."""
    return {"message": "One Company API v1"}
