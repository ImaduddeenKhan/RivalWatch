"""
RivalWatch — Analytics API

Endpoints for dashboard stats, charts, and competitor comparison data.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert, AlertPriority
from app.models.analysis import Analysis
from app.models.competitor import Competitor, CompetitorStatus
from app.models.snapshot import Snapshot
from app.services.scheduler import scheduler_service

router = APIRouter()


@router.get("/overview")
async def dashboard_overview(
    db: AsyncSession = Depends(get_db),
):
    """Dashboard overview statistics."""
    now = datetime.now(timezone.utc)

    total_competitors = (
        await db.execute(select(func.count(Competitor.id)))
    ).scalar() or 0

    active_competitors = (
        await db.execute(
            select(func.count(Competitor.id)).where(
                Competitor.status == CompetitorStatus.ACTIVE
            )
        )
    ).scalar() or 0

    total_alerts = (
        await db.execute(select(func.count(Alert.id)))
    ).scalar() or 0

    unread_alerts = (
        await db.execute(
            select(func.count(Alert.id)).where(Alert.is_read == False)
        )
    ).scalar() or 0

    critical_alerts = (
        await db.execute(
            select(func.count(Alert.id)).where(
                Alert.priority == AlertPriority.CRITICAL,
                Alert.is_read == False,
            )
        )
    ).scalar() or 0

    total_snapshots = (
        await db.execute(select(func.count(Snapshot.id)))
    ).scalar() or 0

    alerts_today = (
        await db.execute(
            select(func.count(Alert.id)).where(
                Alert.created_at >= now - timedelta(hours=24)
            )
        )
    ).scalar() or 0

    # Scheduled jobs info
    jobs = scheduler_service.get_job_info()

    return {
        "total_competitors": total_competitors,
        "active_competitors": active_competitors,
        "total_alerts": total_alerts,
        "unread_alerts": unread_alerts,
        "critical_alerts": critical_alerts,
        "total_snapshots": total_snapshots,
        "alerts_today": alerts_today,
        "active_jobs": len(jobs),
        "scheduled_jobs": jobs,
    }


@router.get("/timeline/{competitor_id}")
async def competitor_timeline(
    competitor_id: int,
    days: int = Query(30, ge=1, le=365),
    db: AsyncSession = Depends(get_db),
):
    """Get a timeline of changes for a competitor."""
    since = datetime.now(timezone.utc) - timedelta(days=days)

    # Get alerts for timeline
    stmt = (
        select(Alert)
        .where(Alert.competitor_id == competitor_id, Alert.created_at >= since)
        .order_by(Alert.created_at.desc())
    )
    result = await db.execute(stmt)
    alerts = result.scalars().all()

    timeline = []
    for alert in alerts:
        timeline.append({
            "id": alert.id,
            "type": "alert",
            "alert_type": alert.alert_type.value if hasattr(alert.alert_type, 'value') else alert.alert_type,
            "priority": alert.priority.value if hasattr(alert.priority, 'value') else alert.priority,
            "title": alert.title,
            "summary": alert.summary,
            "source_url": alert.source_url,
            "timestamp": alert.created_at.isoformat(),
        })

    return {
        "competitor_id": competitor_id,
        "days": days,
        "total_events": len(timeline),
        "timeline": timeline,
    }


@router.get("/comparison")
async def competitor_comparison(
    db: AsyncSession = Depends(get_db),
):
    """Compare all competitors side by side."""
    stmt = select(Competitor).order_by(Competitor.name)
    result = await db.execute(stmt)
    competitors = result.scalars().all()

    now = datetime.now(timezone.utc)
    comparison = []

    for comp in competitors:
        # Alert stats
        total_alerts = (
            await db.execute(
                select(func.count(Alert.id)).where(Alert.competitor_id == comp.id)
            )
        ).scalar() or 0

        recent_alerts = (
            await db.execute(
                select(func.count(Alert.id)).where(
                    Alert.competitor_id == comp.id,
                    Alert.created_at >= now - timedelta(days=7),
                )
            )
        ).scalar() or 0

        snapshot_count = (
            await db.execute(
                select(func.count(Snapshot.id)).where(Snapshot.competitor_id == comp.id)
            )
        ).scalar() or 0

        comparison.append({
            "id": comp.id,
            "name": comp.name,
            "website": comp.website,
            "industry": comp.industry,
            "status": comp.status.value if hasattr(comp.status, 'value') else comp.status,
            "total_alerts": total_alerts,
            "alerts_last_7d": recent_alerts,
            "total_snapshots": snapshot_count,
            "last_scanned_at": comp.last_scanned_at.isoformat() if comp.last_scanned_at else None,
            "monitoring_frequency": comp.monitoring_frequency,
        })

    return {"competitors": comparison}
