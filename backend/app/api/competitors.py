"""
RivalWatch — Competitors API

CRUD endpoints for managing monitored competitors.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert
from app.models.competitor import Competitor, CompetitorStatus
from app.models.snapshot import Snapshot
from app.schemas.competitor import (
    CompetitorCreate,
    CompetitorListResponse,
    CompetitorResponse,
    CompetitorUpdate,
)
from app.services.scheduler import scheduler_service
from app.utils.helpers import get_logger

logger = get_logger(__name__)
router = APIRouter()


@router.get("", response_model=CompetitorListResponse)
async def list_competitors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: Optional[str] = Query(None, description="Filter by status: active, paused, error"),
    search: Optional[str] = Query(None, description="Search by name"),
    db: AsyncSession = Depends(get_db),
):
    """List all monitored competitors with pagination."""
    stmt = select(Competitor)

    if status:
        try:
            stmt = stmt.where(Competitor.status == CompetitorStatus(status))
        except ValueError:
            pass

    if search:
        stmt = stmt.where(Competitor.name.ilike(f"%{search}%"))

    # Count total
    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    # Paginate
    stmt = stmt.order_by(Competitor.created_at.desc())
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    competitors = result.scalars().all()

    # Enrich with alert/snapshot counts
    items = []
    for comp in competitors:
        # Count alerts
        alert_count = (
            await db.execute(
                select(func.count()).where(Alert.competitor_id == comp.id)
            )
        ).scalar() or 0

        unread_count = (
            await db.execute(
                select(func.count()).where(
                    Alert.competitor_id == comp.id, Alert.is_read == False
                )
            )
        ).scalar() or 0

        snapshot_count = (
            await db.execute(
                select(func.count()).where(Snapshot.competitor_id == comp.id)
            )
        ).scalar() or 0

        resp = CompetitorResponse.model_validate(comp)
        resp.total_alerts = alert_count
        resp.unread_alerts = unread_count
        resp.total_snapshots = snapshot_count
        resp.monitoring_urls = comp.monitoring_urls or []
        items.append(resp)

    return CompetitorListResponse(
        items=items, total=total, page=page, page_size=page_size
    )


@router.get("/{competitor_id}", response_model=CompetitorResponse)
async def get_competitor(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific competitor by ID."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    resp = CompetitorResponse.model_validate(competitor)
    resp.monitoring_urls = competitor.monitoring_urls or []
    return resp


@router.post("", response_model=CompetitorResponse, status_code=201)
async def create_competitor(
    data: CompetitorCreate,
    db: AsyncSession = Depends(get_db),
):
    """Add a new competitor to monitor."""
    competitor = Competitor(
        name=data.name,
        website=data.website,
        description=data.description,
        logo_url=data.logo_url,
        industry=data.industry,
        monitoring_urls=data.monitoring_urls,
        monitoring_frequency=data.monitoring_frequency,
    )
    db.add(competitor)
    await db.flush()
    await db.refresh(competitor)

    # Register with scheduler
    scheduler_service.add_competitor_job(competitor)

    logger.info(f"Created competitor: {competitor.name} (id={competitor.id})")

    resp = CompetitorResponse.model_validate(competitor)
    resp.monitoring_urls = competitor.monitoring_urls or []
    return resp


@router.put("/{competitor_id}", response_model=CompetitorResponse)
async def update_competitor(
    competitor_id: int,
    data: CompetitorUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a competitor's settings."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    update_data = data.model_dump(exclude_unset=True)
    if "status" in update_data:
        try:
            update_data["status"] = CompetitorStatus(update_data["status"])
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status value")

    for field, value in update_data.items():
        setattr(competitor, field, value)

    await db.flush()
    await db.refresh(competitor)

    # Update scheduler job
    if competitor.status == CompetitorStatus.ACTIVE:
        scheduler_service.update_competitor_job(competitor)
    else:
        scheduler_service.remove_competitor_job(competitor.id)

    logger.info(f"Updated competitor: {competitor.name} (id={competitor.id})")

    resp = CompetitorResponse.model_validate(competitor)
    resp.monitoring_urls = competitor.monitoring_urls or []
    return resp


@router.delete("/{competitor_id}", status_code=204)
async def delete_competitor(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a competitor and all associated data."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    # Remove scheduler job
    scheduler_service.remove_competitor_job(competitor.id)

    await db.delete(competitor)
    logger.info(f"Deleted competitor: {competitor.name} (id={competitor.id})")


@router.post("/{competitor_id}/scan")
async def trigger_scan(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Manually trigger an immediate scan for a competitor."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    result = await scheduler_service.trigger_scan(competitor_id)
    return {"message": f"Scan triggered for {competitor.name}", "result": result}
