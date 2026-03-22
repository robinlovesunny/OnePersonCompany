"""Engineering Agent (NEXUS) implementation."""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base import BaseAgent
from app.agents.prompt_templates import build_engineering_prompt


class EngineeringAgent(BaseAgent):
    """Engineering Agent - NEXUS: Technical evaluation, architecture, and best practices."""
    
    def __init__(self, agent_id: uuid.UUID, db_session: AsyncSession):
        super().__init__(agent_id, db_session)
    
    def _build_system_prompt(self, memory_context: str, tasks_summary: str) -> str:
        """Build Engineering-specific system prompt with technical focus."""
        return build_engineering_prompt(
            company_name=self.company.name if self.company else "公司",
            industry=self.company.industry if self.company else "综合",
            tasks_summary=tasks_summary,
            memory_context=memory_context,
        )
    
    def _get_responsibilities(self) -> str:
        """Get engineering-specific responsibilities."""
        return """
- 技术方案评估：评估技术选型和架构方案
- 架构设计：设计可扩展、可维护的系统架构
- 代码审查建议：提供代码质量改进建议
- 最佳实践：推广和应用软件工程最佳实践
- 技术债务管理：识别和规划技术债务偿还
"""
