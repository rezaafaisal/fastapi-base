from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", case_sensitive=True)

    PROJECT_NAME: str = "FastAPI Base"
    VERSION: str = "1.0.0"
    API_V1_STR: str = "/api/v1"

    # Database (psycopg2 sync driver)
    DATABASE_URL: str = "postgresql://user:password@localhost:5432/mydb"

    # JWT
    SECRET_KEY: str = "change-this-secret-key-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # CORS
    ALLOWED_ORIGINS: list[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Celery
    USE_CELERY: bool = False
    CELERY_BROKER_URL: str = "redis://localhost:6379/0"
    CELERY_RESULT_BACKEND: str = "redis://localhost:6379/0"
    TIMEZONE: str = "Asia/Jakarta"

    # Monitoring (GlitchTip / Sentry)
    ENVIRONMENT: str = "development"
    GLITCHTIP_DSN: str | None = None


settings = Settings()
