"""Services package."""
from app.services import (
    department_service,
    task_service,
    agent_service,
    message_service,
    settings_service,
    dashboard_service,
)

__all__ = [
    "department_service",
    "task_service",
    "agent_service",
    "message_service",
    "settings_service",
    "dashboard_service",
]

