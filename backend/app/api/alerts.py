"""
RivalWatch — Alerts API

Endpoints for managing and viewing alerts.
"""

from __future__ import annotations

from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert, AlertPriority, AlertType
from app.models.competitor import Competitor
from app.schemas.alert import AlertResponse, AlertStatsResponse

router = APIRouter()


@router.get("", response_model=list[AlertResponse])
async def list_alerts(
    competitor_id: int | None = Query(None, description="Filter by competitor"),
    priority: str | None = Query(None, description="Filter by priority"),
    alert_type: str | None = Query(None, description="Filter by type"),
    is_read: bool | None = Query(None, description="Filter by read status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List alerts with optional filters."""
    stmt = (
        select(Alert, Competitor.name)
        .outerjoin(Competitor, Alert.competitor_id == Competitor.id)
        .order_by(Alert.created_at.desc())
    )

    if competitor_id:
        stmt = stmt.where(Alert.competitor_id == competitor_id)
    if priority:
        try:
            stmt = stmt.where(Alert.priority == AlertPriority(priority))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid priority filter") from None
    if alert_type:
        try:
            stmt = stmt.where(Alert.alert_type == AlertType(alert_type))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid alert_type filter") from None
    if is_read is not None:
        stmt = stmt.where(Alert.is_read.is_(is_read))

    stmt = stmt.offset(offset).limit(limit)
    rows = (await db.execute(stmt)).all()

    responses = []
    for alert, competitor_name in rows:
        resp = AlertResponse.model_validate(alert)
        resp.competitor_name = competitor_name or "Unknown"
        responses.append(resp)

    return responses


@router.put("/{alert_id}/read")
async def mark_alert_read(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Mark an alert as read."""
    alert = await db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")

    alert.is_read = True
    return {"message": "Alert marked as read"}


@router.put("/read-all")
async def mark_all_read(
    competitor_id: int | None = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Mark all alerts as read."""
    stmt = select(Alert).where(Alert.is_read.is_(False))
    if competitor_id:
        stmt = stmt.where(Alert.competitor_id == competitor_id)

    result = await db.execute(stmt)
    alerts = result.scalars().all()

    for alert in alerts:
        alert.is_read = True

    return {"message": f"Marked {len(alerts)} alerts as read"}


@router.delete("/{alert_id}", status_code=204)
async def delete_alert(
    alert_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a single alert."""
    alert = await db.get(Alert, alert_id)
    if not alert:
        raise HTTPException(status_code=404, detail="Alert not found")
    await db.delete(alert)


@router.get("/stats", response_model=AlertStatsResponse)
async def alert_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get alert statistics."""
    now = datetime.now(UTC)

    total = (await db.execute(select(func.count(Alert.id)))).scalar() or 0
    unread = (
        await db.execute(select(func.count(Alert.id)).where(Alert.is_read.is_(False)))
    ).scalar() or 0

    priority_rows = (
        await db.execute(select(Alert.priority, func.count(Alert.id)).group_by(Alert.priority))
    ).all()
    priority_map = {
        (p.value if hasattr(p, "value") else str(p)): count for p, count in priority_rows
    }
    priority_counts = {p.value: priority_map.get(p.value, 0) for p in AlertPriority}

    type_rows = (
        await db.execute(select(Alert.alert_type, func.count(Alert.id)).group_by(Alert.alert_type))
    ).all()
    type_counts = {
        (t.value if hasattr(t, "value") else str(t)): count for t, count in type_rows if count > 0
    }

    last_24h = (
        await db.execute(
            select(func.count(Alert.id)).where(Alert.created_at >= now - timedelta(hours=24))
        )
    ).scalar() or 0

    last_7d = (
        await db.execute(
            select(func.count(Alert.id)).where(Alert.created_at >= now - timedelta(days=7))
        )
    ).scalar() or 0

    return AlertStatsResponse(
        total=total,
        unread=unread,
        by_priority=priority_counts,
        by_type=type_counts,
        last_24h=last_24h,
        last_7d=last_7d,
    )
