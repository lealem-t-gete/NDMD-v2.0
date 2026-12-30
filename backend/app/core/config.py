from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    database_url: str = "postgresql+asyncpg://ndmd:ndmd_secret_change_me@db:5432/ndmd"
    worker_database_url: str = "postgresql://ndmd:ndmd_secret_change_me@db:5432/ndmd"
    redis_url: str = "redis://redis:6379/0"
    jwt_secret_key: str = "super_secret_change_this_in_production_32chars_min"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 60
    poll_interval_seconds: int = 15
    latency_unstable_ms: float = 120.0
    failure_threshold: int = 3
    alert_cooldown_seconds: int = 300
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    webhook_url: str = ""

    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


settings = Settings()
