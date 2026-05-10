"""
Application settings — loaded from .env via pydantic-settings.
All sensitive values are sourced from environment variables only.
"""
 
from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
 
ENV_FILE = Path(__file__).resolve().parent / ".env"
 
 
class Settings(BaseSettings):
    # LLM
    llm_provider: str = Field("openai", env="LLM_PROVIDER")
    openai_api_key: str = Field("", env="OPENAI_API_KEY")
    openai_model: str = Field("gpt-4o", env="OPENAI_MODEL")
    gemini_api_key: str = Field("", env="GEMINI_API_KEY")
    gemini_model: str = Field("gemini-2.0-flash", env="GEMINI_MODEL")
    mistral_api_key: str = Field("", env="MISTRAL_API_KEY")
    mistral_model: str = Field("mistral-large-latest", env="MISTRAL_MODEL")
 
    # JWT
    jwt_secret_key: str = "dev-secret-change-in-prod"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60
 
    # App
    app_env: str = "development"
    max_upload_size_mb: int = 10
    allowed_extensions: str = "pdf,docx,json"
 
    # DB & storage
    database_url: str = "sqlite+aiosqlite:///./hr_agent.db"
    reports_dir: str = "./reports"
    upload_dir: str = "./uploads"
 
    model_config = SettingsConfigDict(
        env_file=str(ENV_FILE),
        env_file_encoding="utf-8",
        env_prefix="",
        extra='ignore',
    )
 
    @property
    def allowed_ext_list(self) -> list[str]:
        return [e.strip().lower() for e in self.allowed_extensions.split(",")]
 
 
@lru_cache
def get_settings() -> Settings:
    s = Settings()
    print(f"Loaded settings: LLM_PROVIDER={s.llm_provider}, GEMINI_MODEL={s.gemini_model}, GEMINI_API_KEY exists={bool(s.gemini_api_key)}")
    return s