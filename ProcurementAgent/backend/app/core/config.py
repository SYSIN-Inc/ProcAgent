from functools import lru_cache
from typing import Any

from pydantic import Field, validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_env: str = Field(default="local", alias="APP_ENV")
    db_url: str = Field(default="sqlite+aiosqlite:///./procurement.db", alias="DATABASE_URL")
    aws_region: str = Field(default="us-east-1", alias="AWS_REGION")
    bedrock_model_id: str = Field(default="anthropic.claude-3-haiku-20240307-v1:0", alias="BEDROCK_MODEL_ID")
    openai_api_key: str | None = Field(default=None, alias="OPENAI_API_KEY")
    embeddings_bucket: str | None = Field(default=None, alias="EMBEDDINGS_BUCKET")
    cors_allow_origins: list[str] = Field(default_factory=lambda: ["*"], alias="CORS_ALLOW_ORIGINS")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")
    auth_jwks_url: str | None = Field(default=None, alias="AUTH_JWKS_URL")
    auth_audience: str | None = Field(default=None, alias="AUTH_AUDIENCE")

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="allow")

    @validator("cors_allow_origins", pre=True)
    def _parse_cors(cls, value: Any) -> list[str]:  # noqa: N805
        if isinstance(value, str):
            return [origin.strip() for origin in value.split(",") if origin.strip()]
        if isinstance(value, (list, tuple)):
            return list(value)
        return ["*"]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    return Settings()  # type: ignore[arg-type]


settings = get_settings()

