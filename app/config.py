from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings, loaded from environment / .env (doc §5.1 config.py)."""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "VisionQA API"

    # Defaults are zero-setup: SQLite file + local Redis. Override in .env /
    # docker-compose with Postgres + managed Redis for production (§10.1).
    database_url: str = "sqlite+aiosqlite:///./visionqa.db"
    redis_url: str = "redis://localhost:6379/0"

    # Auth (§8.1). CHANGE jwt_secret in any real deployment.
    jwt_secret: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 7

    # VLM (§5.2). Provider is "gemini" | "selfhosted"; if the chosen provider
    # isn't configured, the app falls back to a stub so it still runs.
    vlm_provider: str = "gemini"
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"  # vision-capable, fast
    selfhosted_vlm_url: Optional[str] = None

    # Image validation (§5.3 step 3) and caching (§5.3 step 8).
    max_image_bytes: int = 5_000_000  # 5 MB -> 413 above this
    cache_ttl_seconds: int = 86_400  # 24h

    # Per-user quota (§5.3 step 2).
    rate_limit_per_minute: int = 30


settings = Settings()
