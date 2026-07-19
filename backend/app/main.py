"""
RivalWatch — FastAPI Application Entry Point

Main application with lifespan management for scheduler startup/shutdown.
"""

from __future__ import annotations

from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.api.router import api_router
from app.services.scheduler import scheduler_service
from app.utils.helpers import get_logger

logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: startup and shutdown events."""
    # ── Startup ──────────────────────────────────
    logger.info("🔭 RivalWatch starting up...")

    # Initialize database tables
    await init_db()
    logger.info("✅ Database initialized")

    # Start the scheduler
    await scheduler_service.start()
    logger.info("✅ Scheduler started")

    logger.info(f"✅ AI Model: {settings.ai_model}")
    logger.info(f"✅ Dashboard URL: {settings.dashboard_url}")
    logger.info(
        f"✅ Notifications: "
        f"Email={'✓' if settings.email_configured else '✗'} | "
        f"Slack={'✓' if settings.slack_configured else '✗'} | "
        f"Discord={'✓' if settings.discord_configured else '✗'}"
    )

    yield

    # ── Shutdown ─────────────────────────────────
    logger.info("🔭 RivalWatch shutting down...")
    scheduler_service.stop()
    logger.info("✅ Scheduler stopped")


# Create FastAPI app
app = FastAPI(
    title="RivalWatch",
    description="🔭 Real-Time Competitor Intelligence Platform — Open Source",
    version="0.1.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        settings.dashboard_url,
        "http://localhost:3000",
        "http://localhost:3001",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API routes
app.include_router(api_router)


# Health check
@app.get("/health", tags=["System"])
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "version": "0.1.0",
        "service": "RivalWatch API",
    }


@app.get("/", tags=["System"])
async def root():
    """Root endpoint with API information."""
    return {
        "name": "RivalWatch",
        "description": "🔭 Real-Time Competitor Intelligence Platform",
        "version": "0.1.0",
        "docs": "/docs",
        "health": "/health",
        "api": "/api",
    }
