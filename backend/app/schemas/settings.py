"""Settings-related schemas."""
from pydantic import BaseModel, Field


class LLMConfig(BaseModel):
    """LLM configuration."""
    api_base: str = ""
    api_key: str = ""  # Masked when returned
    model: str = ""
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)
    max_tokens: int = Field(default=2048, ge=1, le=1000000)


class LLMConfigUpdate(BaseModel):
    """LLM configuration update (all fields optional)."""
    api_base: str | None = None
    api_key: str | None = None
    model: str | None = None
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    max_tokens: int | None = Field(default=None, ge=1, le=1000000)


class LLMConfigResponse(BaseModel):
    """LLM config response with custom flag."""
    config: LLMConfig
    is_custom: bool = False


class ModelOption(BaseModel):
    """单个模型选项"""
    name: str
    capabilities: list[str] = []


class ModelGroup(BaseModel):
    """按品牌分组的模型"""
    brand: str
    models: list[ModelOption]


class ModelListResponse(BaseModel):
    """模型列表响应"""
    groups: list[ModelGroup]
