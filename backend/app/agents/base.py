"""Base agent class for AI agents."""
import uuid
from datetime import datetime
from typing import Optional, Any

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.models import Agent, ChatMessage, Department, Company, Task
from app.config import settings
from app.utils.crypto import decrypt_api_key
from app.agents.memory_manager import MemoryManager


class BaseAgent:
    """Base class for all AI agents."""
    
    def __init__(self, agent_id: uuid.UUID, db_session: AsyncSession):
        self.agent_id = agent_id
        self.db_session = db_session
        self.agent: Optional[Agent] = None
        self.department: Optional[Department] = None
        self.company: Optional[Company] = None
        self.memory_manager: Optional[MemoryManager] = None
        self._initialized = False
    
    async def initialize(self):
        """Load agent configuration from database."""
        if self._initialized:
            return
        
        # Load agent with department and company
        query = (
            select(Agent)
            .options(
                selectinload(Agent.department).selectinload(Department.company)
            )
            .where(Agent.id == self.agent_id)
        )
        
        result = await self.db_session.execute(query)
        self.agent = result.scalar_one_or_none()
        
        if not self.agent:
            raise ValueError(f"Agent not found: {self.agent_id}")
        
        self.department = self.agent.department
        self.company = self.department.company
        
        # Initialize memory manager
        self.memory_manager = MemoryManager(
            agent_id=self.agent_id,
            department_id=self.department.id,
            company_id=self.company.id,
            db_session=self.db_session,
        )
        
        self._initialized = True
    
    def _get_llm(self):
        """
        Create ChatOpenAI instance.
        
        Priority:
        1. Agent's own model_config (if api_base and api_key exist)
        2. Company's llm_config
        3. Global settings from config.py
        """
        from langchain_openai import ChatOpenAI
        
        # Default values from global settings
        api_base = settings.llm_api_base
        api_key = settings.llm_api_key
        model = settings.llm_model
        temperature = 0.7
        max_tokens = 2000
        
        # Try company config
        if self.company and self.company.llm_config:
            llm_config = self.company.llm_config
            if llm_config.get("api_base"):
                api_base = llm_config["api_base"]
            if llm_config.get("api_key"):
                # Decrypt API key
                api_key = decrypt_api_key(llm_config["api_key"])
            if llm_config.get("model"):
                model = llm_config["model"]
            if llm_config.get("temperature") is not None:
                temperature = llm_config["temperature"]
            if llm_config.get("max_tokens") is not None:
                max_tokens = llm_config["max_tokens"]
        
        # Try agent's own config (highest priority)
        if self.agent and self.agent.model_config_data:
            agent_config = self.agent.model_config_data
            if agent_config.get("api_base"):
                api_base = agent_config["api_base"]
            if agent_config.get("api_key"):
                # Decrypt API key
                api_key = decrypt_api_key(agent_config["api_key"])
            if agent_config.get("model"):
                model = agent_config["model"]
            if agent_config.get("temperature") is not None:
                temperature = agent_config["temperature"]
            if agent_config.get("max_tokens") is not None:
                max_tokens = agent_config["max_tokens"]
        
        # Check if API key is valid
        if not api_key or api_key == "your-api-key-here":
            raise ValueError("LLM API Key not configured")
        
        return ChatOpenAI(
            base_url=api_base,
            api_key=api_key,
            model=model,
            temperature=temperature,
            max_tokens=max_tokens,
            timeout=30,  # 30 second timeout
        )
    
    def _build_system_prompt(self, memory_context: str, tasks_summary: str) -> str:
        """
        Build system prompt using templates.
        
        Subclasses should override this to provide agent-specific prompts.
        """
        from app.agents.prompt_templates import SYSTEM_PROMPT_TEMPLATE
        
        return SYSTEM_PROMPT_TEMPLATE.format(
            company_name=self.company.name if self.company else "公司",
            department_name=self.department.name if self.department else "部门",
            codename=self.agent.codename if self.agent else "Agent",
            personality_description=self._get_personality_description(),
            communication_style=self._get_communication_style(),
            responsibilities=self._get_responsibilities(),
            industry=self.company.industry if self.company else "综合",
            active_tasks_summary=tasks_summary or "暂无活跃任务",
            memory_context=memory_context or "暂无历史对话",
        )
    
    def _get_personality_description(self) -> str:
        """Get personality description. Override in subclasses."""
        if self.agent and self.agent.personality_traits:
            traits = self.agent.personality_traits.get("traits", [])
            return "、".join(traits) if traits else "专业、高效"
        return "专业、高效"
    
    def _get_communication_style(self) -> str:
        """Get communication style. Override in subclasses."""
        if self.agent and self.agent.personality_traits:
            return self.agent.personality_traits.get("style", "清晰、简洁")
        return "清晰、简洁"
    
    def _get_responsibilities(self) -> str:
        """Get responsibilities. Override in subclasses."""
        return "协助用户完成工作任务"
    
    async def _get_tasks_summary(self) -> str:
        """Get summary of active tasks for this department."""
        if not self.department:
            return "暂无活跃任务"
        
        # Query active tasks for this department's company
        query = (
            select(Task)
            .where(
                Task.company_id == self.company.id,
                Task.status.in_(["pending", "in_progress"]),
            )
            .order_by(Task.created_at.desc())
            .limit(5)
        )
        
        result = await self.db_session.execute(query)
        tasks = result.scalars().all()
        
        if not tasks:
            return "暂无活跃任务"
        
        # Format tasks summary
        summary_parts = []
        for task in tasks:
            priority = task.priority.upper() if task.priority else "P2"
            status_map = {"pending": "待处理", "in_progress": "进行中"}
            status = status_map.get(task.status, task.status)
            summary_parts.append(f"- [{priority}] {task.title} ({status})")
        
        return "\n".join(summary_parts)
    
    async def _save_message(
        self,
        content: str,
        sender_type: str,
        message_type: str = "text",
    ) -> ChatMessage:
        """Save message to chat_messages table."""
        message = ChatMessage(
            company_id=self.company.id,
            sender_type=sender_type,
            agent_id=self.agent_id if sender_type == "agent" else None,
            department_id=self.department.id,
            content=content,
            message_type=message_type,
        )
        self.db_session.add(message)
        await self.db_session.flush()
        await self.db_session.refresh(message)
        
        # Invalidate cache
        if self.memory_manager:
            await self.memory_manager.invalidate_cache()
        
        return message
    
    async def chat(self, user_message: str, context: dict = None) -> dict:
        """
        Core chat method.
        
        Args:
            user_message: User's message content
            context: Optional context dict
            
        Returns:
            Chat response dict
        """
        from langchain_core.messages import SystemMessage, HumanMessage, AIMessage
        
        # Initialize if needed
        await self.initialize()
        
        # Save user message first
        await self._save_message(user_message, "user")
        
        try:
            # Get memory context
            memory_context = await self.memory_manager.build_memory_context()
            
            # Get tasks summary
            tasks_summary = await self._get_tasks_summary()
            
            # Build system prompt
            system_prompt = self._build_system_prompt(memory_context, tasks_summary)
            
            # Build message list for LLM
            messages = [SystemMessage(content=system_prompt)]
            
            # Add recent conversation history
            recent_messages = await self.memory_manager.get_conversation_context(limit=10)
            for msg in recent_messages[:-1]:  # Exclude the last user message we just saved
                if msg["role"] == "user":
                    messages.append(HumanMessage(content=msg["content"]))
                else:
                    messages.append(AIMessage(content=msg["content"]))
            
            # Add current user message
            messages.append(HumanMessage(content=user_message))
            
            # Call LLM
            llm = self._get_llm()
            response = await llm.ainvoke(messages)
            agent_reply = response.content
            
            if not agent_reply:
                agent_reply = "抱歉，我暂时无法回答，请稍后重试"
            
        except ValueError as e:
            # API key not configured
            error_msg = str(e)
            if "not configured" in error_msg.lower() or "api key" in error_msg.lower():
                agent_reply = "请先在设置中配置 LLM API Key"
            else:
                agent_reply = f"配置错误：{error_msg}"
        except Exception as e:
            # Handle various errors with specific messages
            error_str = str(e).lower()
            if "timeout" in error_str:
                agent_reply = "请求超时，请稍后重试"
            elif "invalid_api_key" in error_str or "incorrect api key" in error_str:
                agent_reply = "API Key 无效，请在设置中检查并重新配置"
            elif "unauthorized" in error_str or "401" in error_str or "authentication" in error_str:
                agent_reply = "API Key 认证失败，请检查 Key 是否正确"
            elif "model" in error_str and ("not found" in error_str or "does not exist" in error_str or "not exist" in error_str):
                agent_reply = "模型不存在或不可用，请在设置中检查模型名称"
            elif "connection" in error_str or "network" in error_str or "connect" in error_str:
                agent_reply = "网络连接异常，请检查 API Base URL 配置是否正确"
            elif "rate" in error_str and "limit" in error_str:
                agent_reply = "请求频率超限，请稍后重试"
            elif "insufficient" in error_str and ("quota" in error_str or "balance" in error_str):
                agent_reply = "API 额度不足，请检查账户余额"
            else:
                agent_reply = f"请求失败：{str(e)[:200]}"
        
        # Save agent reply
        agent_message = await self._save_message(agent_reply, "agent")
        
        return {
            "message_id": str(agent_message.id),
            "content": agent_reply,
            "agent_id": str(self.agent_id),
            "agent_name": self.agent.name if self.agent else "Agent",
            "timestamp": agent_message.created_at,
            "metadata": {},
        }
