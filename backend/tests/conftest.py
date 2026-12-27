"""
RivalWatch — Pytest Fixtures

Isolates every test session against a fresh temporary SQLite database so
running pytest never touches backend/data/rivalwatch.db.
"""

from __future__ import annotations

import os
import tempfile
from pathlib import Path

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

# Disable automatic background Playwright scans during API tests
os.environ["AUTO_SCAN_ON_CREATE"] = "false"

from app import database
from app.config import settings
from app.database import Base, get_db
from app.main import app


@pytest.fixture
async def client(tmp_path: Path):
    """Create an async test client backed by an isolated temporary SQLite DB."""
    db_file = tmp_path / "test_rivalwatch.db"
    test_db_url = f"sqlite+aiosqlite:///{db_file.as_posix()}"

    test_engine = create_async_engine(
        test_db_url,
        connect_args={"check_same_thread": False},
    )
    test_session_maker = async_sessionmaker(
        test_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    async with test_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    async def override_get_db():
        async with test_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception:
                await session.rollback()
                raise

    orig_session_maker = database.async_session_maker
    orig_auto_scan = settings.auto_scan_on_create
    database.async_session_maker = test_session_maker
    settings.auto_scan_on_create = False
    app.dependency_overrides[get_db] = override_get_db

    try:
        transport = ASGITransport(app=app)
        async with AsyncClient(transport=transport, base_url="http://test") as ac:
            yield ac
    finally:
        app.dependency_overrides.clear()
        database.async_session_maker = orig_session_maker
        settings.auto_scan_on_create = orig_auto_scan
        await test_engine.dispose()
        if db_file.exists():
            db_file.unlink(missing_ok=True)
        # Ensure tempfile import stays unused-free on older environments
        _ = tempfile.gettempdir()
