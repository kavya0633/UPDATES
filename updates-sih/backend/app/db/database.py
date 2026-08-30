"""Async SQLAlchemy engine and session management."""
from __future__ import annotations

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings

engine = create_async_engine(settings.DATABASE_URL, echo=False, pool_pre_ping=True)

AsyncSessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)


class Base(DeclarativeBase):
    pass


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with AsyncSessionLocal() as session:
        yield session


async def init_models() -> None:
    """Create tables if they do not exist yet.

    For Phase 1 we use SQLAlchemy metadata.create_all for simplicity and
    reproducibility in the SIH demo environment. A migration tool (Alembic)
    should be introduced once the schema stabilizes across later phases.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
