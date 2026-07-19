"""
RivalWatch — Alerts API

Endpoints for managing and viewing alerts.
"""

from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select, case
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert, AlertPriority, AlertType
from app.models.competitor import Competitor
from app.schemas.alert import AlertResponse, AlertStatsResponse

router = APIRouter()


@router.get("", response_model=list[AlertResponse])
async def list_alerts(
    competitor_id: Optional[int] = Query(None, description="Filter by competitor"),
    priority: Optional[str] = Query(None, description="Filter by priority"),
    alert_type: Optional[str] = Query(None, description="Filter by type"),
    is_read: Optional[bool] = Query(None, description="Filter by read status"),
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: AsyncSession = Depends(get_db),
):
    """List alerts with optional filters."""
    stmt = select(Alert).order_by(Alert.created_at.desc())

    if competitor_id:
        stmt = stmt.where(Alert.competitor_id == competitor_id)
    if priority:
        try:
            stmt = stmt.where(Alert.priority == AlertPriority(priority))
        except ValueError:
            pass
    if alert_type:
        try:
            stmt = stmt.where(Alert.alert_type == AlertType(alert_type))
        except ValueError:
            pass
    if is_read is not None:
        stmt = stmt.where(Alert.is_read == is_read)

    stmt = stmt.offset(offset).limit(limit)
    result = await db.execute(stmt)
    alerts = result.scalars().all()

    # Enrich with competitor name
    responses = []
    for alert in alerts:
        resp = AlertResponse.model_validate(alert)
        competitor = await db.get(Competitor, alert.competitor_id)
        resp.competitor_name = competitor.name if competitor else "Unknown"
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
    competitor_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
):
    """Mark all alerts as read."""
    stmt = select(Alert).where(Alert.is_read == False)
    if competitor_id:
        stmt = stmt.where(Alert.competitor_id == competitor_id)

    result = await db.execute(stmt)
    alerts = result.scalars().all()

    for alert in alerts:
        alert.is_read = True

    return {"message": f"Marked {len(alerts)} alerts as read"}


@router.get("/stats", response_model=AlertStatsResponse)
async def alert_stats(
    db: AsyncSession = Depends(get_db),
):
    """Get alert statistics."""
    now = datetime.now(timezone.utc)

    total = (await db.execute(select(func.count(Alert.id)))).scalar() or 0
    unread = (
        await db.execute(
            select(func.count(Alert.id)).where(Alert.is_read == False)
        )
    ).scalar() or 0

    # By priority
    priority_counts = {}
    for p in AlertPriority:
        count = (
            await db.execute(
                select(func.count(Alert.id)).where(Alert.priority == p)
            )
        ).scalar() or 0
        priority_counts[p.value] = count

    # By type
    type_counts = {}
    for t in AlertType:
        count = (
            await db.execute(
                select(func.count(Alert.id)).where(Alert.alert_type == t)
            )
        ).scalar() or 0
        if count > 0:
            type_counts[t.value] = count

    # Last 24h and 7d
    last_24h = (
        await db.execute(
            select(func.count(Alert.id)).where(
                Alert.created_at >= now - timedelta(hours=24)
            )
        )
    ).scalar() or 0

    last_7d = (
        await db.execute(
            select(func.count(Alert.id)).where(
                Alert.created_at >= now - timedelta(days=7)
            )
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
