import os
from pathlib import Path
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "sqlite+aiosqlite:///./llm_routing.db"
    cache_backend: str = "file"  # "file" = survives restarts (recommended local); "memory" = in-process only
    cache_file_dir: str = ".llm_cache"
    cache_ttl_seconds: int = 86400
    cache_max_size: int = 10000
    openai_api_key: str = ""
    anthropic_api_key: str = ""
    log_level: str = "INFO"
    default_strategy: str = "adaptive"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"


_settings: Settings | None = None


def get_settings() -> Settings:
    global _settings
    if _settings is None:
        _settings = Settings()
    return _settings
