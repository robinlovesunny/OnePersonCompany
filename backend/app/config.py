from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application configuration settings."""
    
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
    )
    
    # Database
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/one_company"
    
    # Redis
    redis_url: str = "redis://localhost:6379/0"
    
    # LLM Configuration
    llm_api_base: str = "https://dashscope.aliyuncs.com/compatible-mode/v1"
    llm_api_key: str = "your-api-key-here"
    llm_model: str = "qwen-plus"
    
    # Security
    secret_key: str = "your-secret-key-for-encryption"


settings = Settings()
