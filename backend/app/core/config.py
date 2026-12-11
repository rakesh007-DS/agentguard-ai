from functools import lru_cache

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = "AgentGuard AI"
    app_env: str = "development"
    app_port: int = 8000
    log_level: str = "INFO"

    agentguard_rate_limit_enabled: bool = False
    agentguard_rate_limit_requests: int = 10

    agentguard_auth_required: bool = False
    agentguard_access_key: SecretStr = SecretStr("")

    groq_api_key: SecretStr = SecretStr("")
    openrouter_api_key: SecretStr = SecretStr("")

    groq_base_url: str = "https://api.groq.com/openai/v1"
    openrouter_base_url: str = "https://openrouter.ai/api/v1"

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore"
    )


@lru_cache
def get_settings() -> Settings:
    return Settings()
