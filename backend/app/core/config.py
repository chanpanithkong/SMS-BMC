from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    APP_NAME: str = "SMS-BMC School Management System"
    APP_ENV: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "postgresql+asyncpg://sms_user:sms_pass@postgres:5432/sms_bmc"
    DATABASE_SYNC_URL: str = "postgresql+psycopg2://sms_user:sms_pass@postgres:5432/sms_bmc"
    # Restricted role the app switches to on connect; superusers and owners bypass RLS
    DB_APP_ROLE: str = "sms_app"

    REDIS_URL: str = "redis://redis:6379/0"

    MINIO_ENDPOINT: str = "http://minio:9000"
    MINIO_PUBLIC_ENDPOINT: str = "http://localhost:9000"
    MINIO_ACCESS_KEY: str = "minioadmin"
    MINIO_SECRET_KEY: str = "minioadmin123"
    MINIO_BUCKET: str = "sms-bmc-files"
    MINIO_REGION: str = "us-east-1"

    JWT_SECRET_KEY: str = "sms-bmc-super-secret-jwt-key-change-in-production-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7
    ENCRYPTION_KEY: str = "sms-bmc-fernet-seed-key-change-in-prod-32b"

    LOGIN_MAX_FAILED_ATTEMPTS: int = 5
    LOGIN_LOCKOUT_MINUTES: int = 15
    RATE_LIMIT_LOGIN_PER_MIN: int = 30
    RATE_LIMIT_API_PER_MIN: int = 600

    DEFAULT_TIMEZONE: str = "Asia/Phnom_Penh"
    DEFAULT_CURRENCY: str = "USD"
    EXCHANGE_RATE_KHR: float = 4100.0
    BACKUP_DIR: str = "/backups"
    CORS_ORIGINS: str = "http://localhost:3000,http://localhost:3001,http://localhost:8080,http://localhost:8081"

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()
