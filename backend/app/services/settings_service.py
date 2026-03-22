"""Settings service."""
import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm.attributes import flag_modified

from app.models import Company, Agent, Department
from app.utils.crypto import encrypt_api_key, decrypt_api_key, mask_api_key

DEFAULT_COMPANY_ID = uuid.UUID("00000000-0000-0000-0000-000000000001")


async def get_global_llm_config(db: AsyncSession) -> dict:
    """Get global LLM config from company settings."""
    result = await db.execute(
        select(Company).where(Company.id == DEFAULT_COMPANY_ID)
    )
    company = result.scalar_one_or_none()
    if not company:
        return {
            "api_base": "",
            "api_key": "",
            "model": "",
            "temperature": 0.7,
            "max_tokens": 2048,
        }
    
    config = company.llm_config or {}
    
    # Decrypt and mask API key
    api_key = config.get("api_key", "")
    if api_key:
        try:
            decrypted = decrypt_api_key(api_key)
            api_key = mask_api_key(decrypted)
        except Exception:
            api_key = mask_api_key(api_key)
    
    return {
        "api_base": config.get("api_base", ""),
        "api_key": api_key,
        "model": config.get("model", ""),
        "temperature": config.get("temperature", 0.7),
        "max_tokens": config.get("max_tokens", 2048),
    }


async def update_global_llm_config(db: AsyncSession, data: dict) -> dict:
    """Update global LLM config."""
    result = await db.execute(
        select(Company).where(Company.id == DEFAULT_COMPANY_ID)
    )
    company = result.scalar_one_or_none()
    if not company:
        return None
    
    config = company.llm_config or {}
    
    # Update config fields
    if data.get("api_base") is not None:
        config["api_base"] = data["api_base"]
    if data.get("model") is not None:
        config["model"] = data["model"]
    if data.get("temperature") is not None:
        config["temperature"] = data["temperature"]
    if data.get("max_tokens") is not None:
        config["max_tokens"] = data["max_tokens"]
    
    # Encrypt API key if provided
    if data.get("api_key") is not None:
        config["api_key"] = encrypt_api_key(data["api_key"])
    
    company.llm_config = config
    flag_modified(company, "llm_config")
    await db.flush()
    await db.refresh(company)
    
    # Return with masked API key
    return await get_global_llm_config(db)


async def get_department_llm_config(
    db: AsyncSession, department_id: uuid.UUID
) -> dict | None:
    """Get department-level LLM config."""
    # Find the agent for this department
    result = await db.execute(
        select(Agent)
        .where(Agent.department_id == department_id)
        .where(Agent.is_active == True)
        .limit(1)
    )
    agent = result.scalar_one_or_none()
    
    if not agent or not agent.model_config_data:
        # Return global config with is_custom=False
        global_config = await get_global_llm_config(db)
        return {"config": global_config, "is_custom": False}
    
    config = agent.model_config_data
    
    # Decrypt and mask API key if present
    api_key = config.get("api_key", "")
    if api_key:
        try:
            decrypted = decrypt_api_key(api_key)
            api_key = mask_api_key(decrypted)
        except Exception:
            api_key = mask_api_key(api_key)
    
    return {
        "config": {
            "api_base": config.get("api_base", ""),
            "api_key": api_key,
            "model": config.get("model", ""),
            "temperature": config.get("temperature", 0.7),
            "max_tokens": config.get("max_tokens", 2048),
        },
        "is_custom": True,
    }


async def update_department_llm_config(
    db: AsyncSession, department_id: uuid.UUID, data: dict
) -> dict | None:
    """Update department-level LLM config (stored in agent's model_config)."""
    # Find the agent for this department
    result = await db.execute(
        select(Agent)
        .where(Agent.department_id == department_id)
        .where(Agent.is_active == True)
        .limit(1)
    )
    agent = result.scalar_one_or_none()
    
    if not agent:
        return None
    
    config = agent.model_config_data or {}
    
    # Update config fields
    if data.get("api_base") is not None:
        config["api_base"] = data["api_base"]
    if data.get("model") is not None:
        config["model"] = data["model"]
    if data.get("temperature") is not None:
        config["temperature"] = data["temperature"]
    if data.get("max_tokens") is not None:
        config["max_tokens"] = data["max_tokens"]
    
    # Encrypt API key if provided
    if data.get("api_key") is not None:
        config["api_key"] = encrypt_api_key(data["api_key"])
    
    agent.model_config_data = config
    flag_modified(agent, "model_config_data")
    await db.flush()
    await db.refresh(agent)
    
    return await get_department_llm_config(db, department_id)
