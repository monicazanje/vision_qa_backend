from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.config import settings
from app.db.models import Base

engine = create_async_engine(settings.database_url, echo=False, future=True)

SessionLocal = async_sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)


async def get_session() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency yielding an async DB session (doc §5.1 deps.py)."""
    async with SessionLocal() as session:
        yield session


async def init_db() -> None:
    """Create tables on startup. For real migrations, swap in Alembic."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
