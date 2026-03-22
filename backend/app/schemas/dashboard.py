"""Dashboard-related schemas."""
from pydantic import BaseModel


class AgentOverview(BaseModel):
    """Agent info for dashboard."""
    name: str
    codename: str
    avatar_config: dict | None = None


class DepartmentStatsOverview(BaseModel):
    """Department stats for dashboard."""
    total_tasks: int = 0
    pending_tasks: int = 0
    completed_tasks: int = 0
    status: str = "normal"
    recent_activity: str | None = None


class DepartmentOverview(BaseModel):
    """Single department overview."""
    id: str
    name: str
    code: str
    agent: AgentOverview | None = None
    stats: DepartmentStatsOverview


class CompanyOverview(BaseModel):
    """Company info."""
    name: str
    industry: str | None = None


class DashboardSummary(BaseModel):
    """Dashboard summary statistics."""
    total_tasks: int = 0
    pending_tasks: int = 0
    today_tasks: int = 0
    unread_messages: int = 0


class DashboardOverview(BaseModel):
    """Complete dashboard data."""
    company: CompanyOverview
    departments: list[DepartmentOverview]
    summary: DashboardSummary
