"""
RivalWatch — System Status & Diagnostics API

Provides real runtime configuration status and notification test triggers
without exposing any secret API keys or passwords.
"""

from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.alert import Alert
from app.models.competitor import Competitor
from app.models.snapshot import Snapshot
from app.services.ai_engine import ai_engine
from app.services.notifier import notifier_service
from app.services.scheduler import scheduler_service

router = APIRouter()


class TestNotificationRequest(BaseModel):
    """Request payload for testing notification delivery."""

    channel: Literal["email", "slack", "discord", "all"] = "all"


@router.get("/status")
async def system_status(db: AsyncSession = Depends(get_db)):
    """Return real configuration and runtime health info (no secrets)."""
    total_competitors = (await db.execute(select(func.count(Competitor.id)))).scalar() or 0
    total_snapshots = (await db.execute(select(func.count(Snapshot.id)))).scalar() or 0
    total_alerts = (await db.execute(select(func.count(Alert.id)))).scalar() or 0

    return {
        "version": "0.1.0",
        "ai": {
            "configured": ai_engine.is_configured(),
            "provider": ai_engine.provider,
            "model": ai_engine.model,
            "mode": "ai" if ai_engine.is_configured() else "diff_fallback",
            "ollama_base_url": settings.ollama_base_url if ai_engine.provider == "ollama" else None,
        },
        "notifications": {
            "email": settings.email_configured,
            "slack": settings.slack_configured,
            "discord": settings.discord_configured,
        },
        "scheduler": {
            "running": scheduler_service.scheduler.running,
            "active_jobs": len(scheduler_service.get_job_info()),
            "running_scans": scheduler_service.get_running_scans(),
        },
        "database": {
            "engine": "sqlite" if "sqlite" in settings.resolved_database_url else "other",
            "competitors": total_competitors,
            "snapshots": total_snapshots,
            "alerts": total_alerts,
        },
    }


@router.post("/test-notification")
async def test_notification(payload: TestNotificationRequest):
    """Send a test alert to one or all configured notification channels."""
    channel = None if payload.channel == "all" else payload.channel

    if channel == "email" and not settings.email_configured:
        raise HTTPException(status_code=400, detail="Email SMTP settings are not configured in .env")
    if channel == "slack" and not settings.slack_configured:
        raise HTTPException(status_code=400, detail="SLACK_WEBHOOK_URL is not configured in .env")
    if channel == "discord" and not settings.discord_configured:
        raise HTTPException(status_code=400, detail="DISCORD_WEBHOOK_URL is not configured in .env")

    results = await notifier_service.send_alert(
        title="RivalWatch Test Notification",
        summary="If you received this message, your notification channel is working properly.",
        competitor_name="RivalWatch System",
        priority="low",
        alert_type="general",
        source_url=settings.dashboard_url,
        channel=channel,
    )

    if not results:
        raise HTTPException(
            status_code=400,
            detail="No notification channels are configured in .env yet.",
        )

    return {"results": results, "ok": any(results.values())}
