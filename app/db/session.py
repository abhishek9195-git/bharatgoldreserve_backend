# app/db/session.py

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from app.core.config import settings

engine = create_async_engine(
    settings.ASYNC_DB_URL,
    echo=False,
    pool_size=20,
    max_overflow=10,
    pool_timeout=30,
    pool_pre_ping=True,
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# ✅ CORRECT DEPENDENCY (No explicit await session.close())
async def get_db():
    print("--> [get_db] Opening DB Session")
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            session.close()

async_session = AsyncSessionLocal