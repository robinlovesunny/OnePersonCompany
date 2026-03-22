"""Settings-related schemas."""
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM configuration."""
    api_base: str = ""
    api_key: str = ""  # Masked when returned
    model: str = ""
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=1, le=32768)


class LLMConfigUpdate(BaseModel):
    """LLM configuration update (all fields optional)."""
    api_base: str | None = None
    api_key: str | None = None
    model: str | None = None
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=None, ge=1, le=32768)


class LLMConfigResponse(BaseModel):
    """LLM config response with custom flag."""
    config: LLMConfig
    is_custom: bool = False
