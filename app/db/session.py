from sqlalchemy.ext.asyncio import (
    create_async_engine,
    AsyncSession,
    async_sessionmaker
)
from sqlalchemy.pool import NullPool

from app.core.config import settings


# ✅ 1. Create Async Engine (Connection Pool)
engine = create_async_engine(
    settings.ASYNC_DB_URL,
    echo=False,  # set True only for debugging
    pool_size=5,            # max persistent connections
    max_overflow=10,        # extra temporary connections
    pool_timeout=30,        # wait time before failure
    pool_recycle=1800,      # reconnect after 30 mins (avoid MySQL timeout)
    pool_pre_ping=True      # validate connection before use ✅
)


# ✅ 2. Session Factory
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False  # ✅ prevents auto-expiry issues
)


# ✅ 3. Dependency (used in routes)
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()  # optional but explicit ✅

# Helper for scripts
async_session = AsyncSessionLocal