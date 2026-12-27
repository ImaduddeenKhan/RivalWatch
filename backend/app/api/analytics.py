"""
RivalWatch — Analytics API

Endpoints for dashboard stats, charts, and competitor comparison data.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.alert import Alert, AlertPriority
from app.models.competitor import Competitor, CompetitorStatus
from app.models.snapshot import Snapshot
from app.services.notifier import notifier_service
from app.services.scheduler import scheduler_service

router = APIRouter()


@router.get("/overview")
async def dashboard_overview(
    db: AsyncSession = Depends(get_db),
):
    """Dashboard overview statistics."""
    now = datetime.now(UTC)

    total_competitors = (await db.execute(select(func.count(Competitor.id)))).scalar() or 0

    active_competitors = (
        await db.execute(
            select(func.count(Competitor.id)).where(Competitor.status == CompetitorStatus.ACTIVE)
        )
    ).scalar() or 0

    total_alerts = (await db.execute(select(func.count(Alert.id)))).scalar() or 0

    unread_alerts = (
        await db.execute(select(func.count(Alert.id)).where(Alert.is_read.is_(False)))
    ).scalar() or 0

    critical_alerts = (
        await db.execute(
            select(func.count(Alert.id)).where(
                Alert.priority == AlertPriority.CRITICAL,
                Alert.is_read.is_(False),
            )
        )
    ).scalar() or 0

    total_snapshots = (await db.execute(select(func.count(Snapshot.id)))).scalar() or 0

    snapshots_today = (
        await db.execute(
            select(func.count(Snapshot.id)).where(Snapshot.created_at >= now - timedelta(hours=24))
        )
    ).scalar() or 0

    alerts_today = (
        await db.execute(
            select(func.count(Alert.id)).where(Alert.created_at >= now - timedelta(hours=24))
        )
    ).scalar() or 0

    jobs = scheduler_service.get_job_info()

    return {
        "total_competitors": total_competitors,
        "active_competitors": active_competitors,
        "total_alerts": total_alerts,
        "unread_alerts": unread_alerts,
        "critical_alerts": critical_alerts,
        "total_snapshots": total_snapshots,
        "snapshots_today": snapshots_today,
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
    since = datetime.now(UTC) - timedelta(days=days)

    stmt = (
        select(Alert)
        .where(Alert.competitor_id == competitor_id, Alert.created_at >= since)
        .order_by(Alert.created_at.desc())
    )
    result = await db.execute(stmt)
    alerts = result.scalars().all()

    timeline = [
        {
            "id": alert.id,
            "type": "alert",
            "alert_type": alert.alert_type.value if hasattr(alert.alert_type, "value") else alert.alert_type,
            "priority": alert.priority.value if hasattr(alert.priority, "value") else alert.priority,
            "title": alert.title,
            "summary": alert.summary,
            "source_url": alert.source_url,
            "timestamp": alert.created_at.isoformat(),
        }
        for alert in alerts
    ]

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
    competitors = (await db.execute(select(Competitor).order_by(Competitor.name))).scalars().all()
    now = datetime.now(UTC)

    total_alert_map = dict(
        (
            await db.execute(select(Alert.competitor_id, func.count(Alert.id)).group_by(Alert.competitor_id))
        ).all()
    )
    recent_alert_map = dict(
        (
            await db.execute(
                select(Alert.competitor_id, func.count(Alert.id))
                .where(Alert.created_at >= now - timedelta(days=7))
                .group_by(Alert.competitor_id)
            )
        ).all()
    )
    snapshot_map = dict(
        (
            await db.execute(
                select(Snapshot.competitor_id, func.count(Snapshot.id)).group_by(Snapshot.competitor_id)
            )
        ).all()
    )

    comparison = [
        {
            "id": comp.id,
            "name": comp.name,
            "website": comp.website,
            "industry": comp.industry,
            "status": comp.status.value if hasattr(comp.status, "value") else comp.status,
            "total_alerts": total_alert_map.get(comp.id, 0),
            "alerts_last_7d": recent_alert_map.get(comp.id, 0),
            "total_snapshots": snapshot_map.get(comp.id, 0),
            "last_scanned_at": comp.last_scanned_at.isoformat() if comp.last_scanned_at else None,
            "monitoring_frequency": comp.monitoring_frequency,
        }
        for comp in competitors
    ]

    return {"competitors": comparison}


async def _build_digest_data(db: AsyncSession, days: int) -> dict[str, object]:
    now = datetime.now(UTC)
    since = now - timedelta(days=days)

    rows = (
        await db.execute(
            select(Alert, Competitor.name)
            .outerjoin(Competitor, Alert.competitor_id == Competitor.id)
            .where(Alert.created_at >= since)
            .order_by(Alert.created_at.desc())
            .limit(100)
        )
    ).all()

    snapshots_count = (
        await db.execute(select(func.count(Snapshot.id)).where(Snapshot.created_at >= since))
    ).scalar() or 0

    priority_counts = {"critical": 0, "high": 0, "medium": 0, "low": 0}
    comp_counts: dict[str, int] = {}
    highlights: list[dict[str, str]] = []

    for alert, comp_name in rows:
        prio = alert.priority.value if hasattr(alert.priority, "value") else str(alert.priority)
        priority_counts[prio] = priority_counts.get(prio, 0) + 1
        label = comp_name or "Unknown"
        comp_counts[label] = comp_counts.get(label, 0) + 1
        if len(highlights) < 8:
            highlights.append(
                {
                    "competitor": label,
                    "priority": prio,
                    "title": alert.title,
                    "summary": alert.summary,
                    "created_at": alert.created_at.isoformat(),
                }
            )

    top_competitors = [
        {"name": name, "alerts": count}
        for name, count in sorted(comp_counts.items(), key=lambda item: item[1], reverse=True)[:5]
    ]

    summary_lines = [
        f"RivalWatch {days}-day digest: {len(rows)} alert(s) across {snapshots_count} snapshot(s).",
        f"Breakdown — Critical: {priority_counts['critical']}, High: {priority_counts['high']}, "
        f"Medium: {priority_counts['medium']}, Low: {priority_counts['low']}.",
    ]
    if top_competitors:
        summary_lines.append(
            "Most active: " + ", ".join(f"{c['name']} ({c['alerts']})" for c in top_competitors)
        )

    return {
        "days": days,
        "total_alerts": len(rows),
        "total_snapshots": snapshots_count,
        "by_priority": priority_counts,
        "top_competitors": top_competitors,
        "highlights": highlights,
        "summary_text": " ".join(summary_lines),
    }


@router.get("/digest")
async def get_digest(
    days: int = Query(7, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
):
    """Preview a rolled-up competitor intelligence digest."""
    return await _build_digest_data(db, days)


@router.post("/digest/send")
async def send_digest(
    days: int = Query(7, ge=1, le=90),
    db: AsyncSession = Depends(get_db),
):
    """Dispatch the intelligence digest to all configured notification channels."""
    if not (settings.email_configured or settings.slack_configured or settings.discord_configured):
        raise HTTPException(
            status_code=400,
            detail="No notification channels configured in .env yet (Email, Slack, or Discord).",
        )

    digest = await _build_digest_data(db, days)
    results = await notifier_service.send_alert(
        title=f"RivalWatch {days}-Day Intelligence Digest",
        summary=str(digest["summary_text"]),
        competitor_name="All Monitored Competitors",
        priority="low",
        alert_type="general",
        source_url=settings.dashboard_url,
    )
    return {"digest": digest, "results": results, "ok": any(results.values())}
