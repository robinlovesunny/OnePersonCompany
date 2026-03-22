"""Memory manager for agent conversation context."""
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import select, desc
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import ChatMessage


class MemoryManager:
    """Manages conversation memory and context for agents."""
    
    def __init__(
        self,
        agent_id: uuid.UUID,
        department_id: uuid.UUID,
        company_id: uuid.UUID,
        db_session: AsyncSession,
    ):
        self.agent_id = agent_id
        self.department_id = department_id
        self.company_id = company_id
        self.db_session = db_session
        self._redis_client = None
        self._redis_available = False
    
    async def _get_redis(self):
        """Try to get Redis client (optional caching)."""
        if self._redis_client is not None:
            return self._redis_client if self._redis_available else None
        
        try:
            import redis.asyncio as redis
            from app.config import settings
            
            self._redis_client = redis.from_url(
                settings.redis_url,
                encoding="utf-8",
                decode_responses=True,
            )
            # Test connection
            await self._redis_client.ping()
            self._redis_available = True
            return self._redis_client
        except Exception:
            # Redis not available, use database fallback
            self._redis_available = False
            return None
    
    async def get_conversation_context(self, limit: int = 10) -> list[dict]:
        """
        Get recent conversation messages.
        
        Args:
            limit: Maximum number of message pairs to retrieve
            
        Returns:
            List of message dicts with 'role' and 'content'
        """
        # Try Redis cache first
        redis_client = await self._get_redis()
        cache_key = f"agent:{self.agent_id}:context"
        
        if redis_client:
            try:
                import json
                cached = await redis_client.get(cache_key)
                if cached:
                    return json.loads(cached)
            except Exception:
                pass
        
        # Fallback to database
        messages = await self._load_messages_from_db(limit * 2)  # limit * 2 for user + agent pairs
        
        # Cache result if Redis available
        if redis_client and messages:
            try:
                import json
                await redis_client.setex(
                    cache_key,
                    1800,  # 30 minutes TTL
                    json.dumps(messages, ensure_ascii=False, default=str),
                )
            except Exception:
                pass
        
        return messages
    
    async def _load_messages_from_db(self, limit: int) -> list[dict]:
        """Load messages from database."""
        # Query recent messages for this department
        query = (
            select(ChatMessage)
            .where(
                ChatMessage.department_id == self.department_id,
                ChatMessage.company_id == self.company_id,
            )
            .order_by(desc(ChatMessage.created_at))
            .limit(limit)
        )
        
        result = await self.db_session.execute(query)
        messages = result.scalars().all()
        
        # Convert to list of dicts and reverse to chronological order
        message_list = []
        for msg in reversed(messages):
            role = "user" if msg.sender_type == "user" else "assistant"
            message_list.append({
                "role": role,
                "content": msg.content,
                "timestamp": msg.created_at.isoformat() if msg.created_at else None,
            })
        
        return message_list
    
    async def get_summary_context(self, recent_limit: int = 10, summary_count: int = 5) -> str:
        """
        Get summary of older conversations beyond the recent limit.
        
        MVP: Simple approach - take first few chars of older messages.
        
        Args:
            recent_limit: Number of recent messages to skip
            summary_count: Number of older messages to summarize
            
        Returns:
            Summary text of older conversations
        """
        # Query older messages
        query = (
            select(ChatMessage)
            .where(
                ChatMessage.department_id == self.department_id,
                ChatMessage.company_id == self.company_id,
            )
            .order_by(desc(ChatMessage.created_at))
            .offset(recent_limit * 2)  # Skip recent conversations
            .limit(summary_count * 2)
        )
        
        result = await self.db_session.execute(query)
        messages = result.scalars().all()
        
        if not messages:
            return ""
        
        # Build simple summary
        summary_parts = []
        for msg in reversed(messages):
            role = "用户" if msg.sender_type == "user" else "Agent"
            # Truncate long messages
            content = msg.content[:100] + "..." if len(msg.content) > 100 else msg.content
            summary_parts.append(f"[{role}] {content}")
        
        return "Earlier conversation summary:\n" + "\n".join(summary_parts)
    
    async def build_memory_context(self) -> str:
        """
        Build complete memory context for the agent.
        
        Returns:
            Formatted memory context string
        """
        # Get recent conversation
        recent_messages = await self.get_conversation_context(limit=10)
        
        # Format recent context
        context_parts = []
        
        if recent_messages:
            context_parts.append("Recent conversations:")
            for msg in recent_messages[-10:]:  # Last 10 messages
                role = "用户" if msg["role"] == "user" else "Agent"
                context_parts.append(f"  [{role}] {msg['content'][:200]}")
        
        # Get summary of older conversations
        summary = await self.get_summary_context()
        if summary:
            context_parts.append("\n" + summary)
        
        return "\n".join(context_parts) if context_parts else "暂无历史对话"
    
    async def invalidate_cache(self):
        """Invalidate the Redis cache for this agent's context."""
        redis_client = await self._get_redis()
        if redis_client:
            try:
                cache_key = f"agent:{self.agent_id}:context"
                await redis_client.delete(cache_key)
            except Exception:
                pass
    
    async def check_first_conversation_today(self) -> bool:
        """
        Check if this is the first conversation today.
        
        Returns:
            True if no messages today, False otherwise
        """
        today_start = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        
        query = (
            select(ChatMessage)
            .where(
                ChatMessage.department_id == self.department_id,
                ChatMessage.company_id == self.company_id,
                ChatMessage.created_at >= today_start,
            )
            .limit(1)
        )
        
        result = await self.db_session.execute(query)
        message = result.scalar_one_or_none()
        
        return message is None
