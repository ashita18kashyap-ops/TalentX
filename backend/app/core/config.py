"""
TalentX application configuration.
Loads environment variables via pydantic-settings.
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # --- Application ---
    app_name: str = "TalentX"
    app_env: str = "development"
    app_debug: bool = True
    backend_port: int = 8000
    frontend_port: int = 3000
    api_v1_str: str = "/api/v1"
    cors_origins: List[str] = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
    ]

    # --- Database ---
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/talentx"

    # --- Security ---
    secret_key: str = "change-this-secret-key-in-production"
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7
    bcrypt_rounds: int = 12

    # --- AI (LLM) ---
    llm_provider: str = "openai"
    llm_api_key: str = ""
    llm_base_url: str = "https://api.openai.com/v1"
    llm_model: str = "gpt-3.5-turbo"

    # --- File Upload ---
    max_upload_mb: int = 10
    upload_dir: str = "./uploads"

    # --- Demo Data ---
    seed_demo_data: bool = True

    # --- Email (optional) ---
    smtp_host: str = ""
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_pass: str = ""
    smtp_from: str = "noreply@talentx.example.com"

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = False


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()