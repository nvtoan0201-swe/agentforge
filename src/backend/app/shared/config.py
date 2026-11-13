"""Application settings. This is the only place that reads environment variables.

Variable names and meanings: docs/analysis-and-design/dev-setup.md, Section 4.1.
"""

from functools import lru_cache
from typing import Literal, Self

from pydantic import Field, SecretStr, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", env_ignore_empty=True, extra="ignore"
    )

    app_env: Literal["development", "test", "production"]
    database_url: str
    test_database_url: str | None = None
    log_level: str = "INFO"
    frontend_url: str
    public_app_url: str

    jwt_secret: SecretStr
    jwt_access_ttl_minutes: int = Field(default=15, gt=0)
    jwt_refresh_ttl_days: int = Field(default=7, gt=0)

    ai_mode: Literal["fake", "live"]
    ai_base_url: str | None = None
    ai_api_key: SecretStr | None = None
    ai_model: str | None = None
    ai_timeout_seconds: float = Field(default=30, gt=0)
    ai_max_output_tokens: int = Field(default=800, gt=0)
    embedding_model: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    fastembed_cache_dir: str = "./.cache/fastembed"
    ai_key_encryption_key: SecretStr | None = None

    storage_dir: str
    max_upload_mb: int = Field(default=10, gt=0)

    hosted_answer_price_cents: int = Field(default=5, ge=0)
    hosted_max_daily_limit: int = Field(default=1000, gt=0)
    hosted_global_daily_limit: int = Field(default=1000, gt=0)
    net_allow_private_hosts: bool = False

    seed_password: SecretStr | None = None

    @model_validator(mode="after")
    def check_live_ai_settings(self) -> Self:
        if self.ai_mode == "live":
            missing = [
                name
                for name in ("ai_base_url", "ai_api_key", "ai_model")
                if not getattr(self, name)
            ]
            if missing:
                names = ", ".join(name.upper() for name in missing)
                raise ValueError(f"AI_MODE=live requires {names}")
        return self

    @model_validator(mode="after")
    def check_ai_key_encryption_key(self) -> Self:
        if self.app_env == "production" and not self.ai_key_encryption_key:
            raise ValueError("APP_ENV=production requires AI_KEY_ENCRYPTION_KEY")
        return self

    @property
    def is_development(self) -> bool:
        return self.app_env == "development"


@lru_cache
def get_settings() -> Settings:
    return Settings()
