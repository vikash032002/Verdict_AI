from __future__ import annotations

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = "sqlite:///./verdict_ai.db"
    cors_origins: str = "http://localhost:3000,http://127.0.0.1:3000"
    auto_create_db: bool = True
    uploads_dir: str = "./uploads"
    gemini_api_key: str | None = None
    gemini_model: str = "gemini-1.5-flash"


settings = Settings()
