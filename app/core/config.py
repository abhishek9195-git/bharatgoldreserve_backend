from functools import lru_cache
import json
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    # ✅ Database URLs
    ASYNC_DB_URL: str
    SYNC_DB_URL: str

    # ✅ App Config
    APP_NAME: str = "Todo API"
    DEBUG: bool = False

    # ✅ Optional: DB components (better security pattern)
    DB_HOST: Optional[str] = None
    DB_PORT: Optional[int] = None
    DB_USER: Optional[str] = None
    DB_PASSWORD: Optional[str] = None
    DB_NAME: Optional[str] = None

    # ✅ Optional: CORS origins support
    ALLOWED_ORIGINS: str = "http://localhost:4321"

    @property
    def allowed_origins(self) -> list[str]:
        if not self.ALLOWED_ORIGINS:
            return []
        value = self.ALLOWED_ORIGINS.strip()
        if value.startswith("[") and value.endswith("]"):
            try:
                parsed = json.loads(value)
                if isinstance(parsed, list):
                    return [origin.strip() for origin in parsed if isinstance(origin, str) and origin.strip()]
            except json.JSONDecodeError:
                pass
        return [origin.strip() for origin in value.split(",") if origin.strip()]

    # ✅ Env loading (Pydantic v2 style)
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
    )

    # ✅ Optional: construct DB URL dynamically (advanced usage)
    def build_async_db_url(self):
        if all([self.DB_HOST, self.DB_USER, self.DB_PASSWORD, self.DB_NAME]):
            return (
                f"postgresql+asyncpg://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )
        return self.ASYNC_DB_URL


# ✅ Singleton settings (best practice)
@lru_cache
def get_settings() -> Settings:
    return Settings() # type: ignore


# ✅ Global instance (used everywhere)
settings = get_settings()