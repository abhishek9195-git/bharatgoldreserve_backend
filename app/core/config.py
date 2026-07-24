from pydantic_settings import BaseSettings, SettingsConfigDict
from functools import lru_cache


class Settings(BaseSettings):
    # ✅ Database URLs
    ASYNC_DB_URL: str
    SYNC_DB_URL: str

    # ✅ App Config
    APP_NAME: str = "Todo API"
    DEBUG: bool = False

    # ✅ Optional: DB components (better security pattern)
    DB_HOST: str | None = None
    DB_PORT: int | None = None
    DB_USER: str | None = None
    DB_PASSWORD: str | None = None
    DB_NAME: str | None = None

    # ✅ Env loading (Pydantic v2 style)
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True
    )

    # ✅ Optional: construct DB URL dynamically (advanced usage)
    def build_async_db_url(self):
        if all([self.DB_HOST, self.DB_USER, self.DB_PASSWORD, self.DB_NAME]):
            return (
                f"mysql+asyncmy://{self.DB_USER}:{self.DB_PASSWORD}"
                f"@{self.DB_HOST}:{self.DB_PORT}/{self.DB_NAME}"
            )
        return self.ASYNC_DB_URL


# ✅ Singleton settings (best practice)
@lru_cache
def get_settings() -> Settings:
    return Settings() # type: ignore


# ✅ Global instance (used everywhere)
settings = get_settings()