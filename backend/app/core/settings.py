"""Application settings loaded from environment variables."""

from functools import lru_cache

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file="backend/.env",
        env_file_encoding="utf-8",
        extra="ignore",
        case_sensitive=False,
    )

    environment: str = "development"
    debug: bool = False
    api_port: int = 8000

    database_url: str = "sqlite:///./zoometf.db"
    secret_key: str = Field(default="", alias="SECRET_KEY")
    access_token_expire_minutes: int = 60
    verification_token_expire_minutes: int = 10
    cors_origins: str = "http://localhost:3000,http://localhost:8080"

    smtp_host: str = "smtp.example.com"
    smtp_port: int = 587
    smtp_user: str = ""
    smtp_password: str = ""
    email_from: str = "no-reply@example.com"
    smtp_use_tls: bool = True

    fmp_key: str = ""
    alpha_vantage_key: str = ""
    twelve_data_api_key: str = ""

    redis_url: str = "redis://localhost:6379/0"
    elasticsearch_url: str = "http://localhost:9200"
    ollama_host: str = "http://localhost:11434"
    ollama_model: str = "llama3:8b"

    @property
    def allowed_origins(self) -> list[str]:
        return [
            origin.strip() for origin in self.cors_origins.split(",") if origin.strip()
        ]

    @property
    def database_url_async(self) -> str:
        if self.database_url.startswith("postgresql://"):
            return self.database_url.replace(
                "postgresql://", "postgresql+asyncpg://", 1
            )
        return self.database_url

    def validate_production(self) -> None:
        if self.environment.lower() == "production" and len(self.secret_key) < 32:
            raise RuntimeError(
                "SECRET_KEY must contain at least 32 characters in production"
            )


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
