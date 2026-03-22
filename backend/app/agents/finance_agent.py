"""Finance Agent (LEDGER) implementation."""
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.agents.base import BaseAgent
from app.agents.prompt_templates import build_finance_prompt


class FinanceAgent(BaseAgent):
    """Finance Agent - LEDGER: Financial analysis, budgeting, and risk assessment."""
    
    def __init__(self, agent_id: uuid.UUID, db_session: AsyncSession):
        super().__init__(agent_id, db_session)
    
    def _build_system_prompt(self, memory_context: str, tasks_summary: str) -> str:
        """Build Finance-specific system prompt with data-driven focus."""
        return build_finance_prompt(
            company_name=self.company.name if self.company else "公司",
            industry=self.company.industry if self.company else "综合",
            tasks_summary=tasks_summary,
            memory_context=memory_context,
        )
    
    def _get_responsibilities(self) -> str:
        """Get finance-specific responsibilities."""
        return """
- 财务分析：提供财务报表分析和建议
- 预算审查：审核和管理公司预算
- 风险评估：识别和评估财务风险
- 税务建议：提供税务规划建议
- 成本控制：监控支出，优化成本结构
"""
