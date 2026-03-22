"""CEO Agent (ATLAS) implementation."""
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Task, Department
from app.agents.base import BaseAgent
from app.agents.prompt_templates import build_ceo_prompt


class CEOAgent(BaseAgent):
    """CEO Agent - ATLAS: Strategic leadership and cross-department coordination."""
    
    def __init__(self, agent_id: uuid.UUID, db_session: AsyncSession):
        super().__init__(agent_id, db_session)
        self._is_first_conversation_today = None
    
    async def initialize(self):
        """Initialize and check if first conversation today."""
        await super().initialize()
        
        # Check if first conversation today for morning briefing
        if self.memory_manager:
            self._is_first_conversation_today = (
                await self.memory_manager.check_first_conversation_today()
            )
    
    def _build_system_prompt(self, memory_context: str, tasks_summary: str) -> str:
        """Build CEO-specific system prompt with global perspective."""
        return build_ceo_prompt(
            company_name=self.company.name if self.company else "公司",
            industry=self.company.industry if self.company else "综合",
            tasks_summary=tasks_summary,
            memory_context=memory_context,
            is_first_conversation_today=bool(self._is_first_conversation_today),
        )
    
    async def _get_tasks_summary(self) -> str:
        """
        Get summary of ALL departments' tasks (CEO has global view).
        """
        if not self.company:
            return "暂无活跃任务"
        
        # Get all departments
        dept_query = (
            select(Department)
            .where(Department.company_id == self.company.id)
        )
        dept_result = await self.db_session.execute(dept_query)
        departments = {d.id: d.name for d in dept_result.scalars().all()}
        
        # Query active tasks across all departments
        query = (
            select(Task)
            .where(
                Task.company_id == self.company.id,
                Task.status.in_(["pending", "in_progress"]),
            )
            .order_by(Task.created_at.desc())
            .limit(10)
        )
        
        result = await self.db_session.execute(query)
        tasks = result.scalars().all()
        
        if not tasks:
            return "暂无活跃任务"
        
        # Format tasks by department for global overview
        summary_parts = ["公司任务概览:"]
        
        for task in tasks:
            priority = task.priority.upper() if task.priority else "P2"
            status_map = {"pending": "待处理", "in_progress": "进行中"}
            status = status_map.get(task.status, task.status)
            summary_parts.append(f"  - [{priority}] {task.title} ({status})")
        
        return "\n".join(summary_parts)
