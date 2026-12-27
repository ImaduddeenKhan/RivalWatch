"""
RivalWatch — Database Setup

Async SQLAlchemy engine and session factory for SQLite.
"""

from __future__ import annotations

import os
from collections.abc import AsyncGenerator
from pathlib import Path

from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config import settings

# Ensure the data directory exists for file-backed SQLite databases
_db_url = settings.resolved_database_url
if "sqlite" in _db_url and ":memory:" not in _db_url:
    db_path_str = _db_url.split(":///", 1)[-1]
    db_dir = Path(db_path_str).parent
    os.makedirs(db_dir, exist_ok=True)

# Create async engine
engine = create_async_engine(
    _db_url,
    echo=settings.log_level.upper() == "DEBUG",
    # SQLite-specific: allow concurrent reads
    connect_args={"check_same_thread": False} if "sqlite" in _db_url else {},
)

# Async session factory
async_session_maker = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class Base(DeclarativeBase):
    """Base class for all SQLAlchemy models."""


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency: yields an async database session."""
    async with async_session_maker() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


async def init_db() -> None:
    """Create all tables (used on startup if no migrations)."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
