"""
RivalWatch — Snapshots API

Endpoints for viewing snapshot history and comparing page versions.
"""

from __future__ import annotations

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.snapshot import Snapshot
from app.schemas.snapshot import SnapshotResponse
from app.services.change_detector import change_detector

router = APIRouter()


@router.get("/competitor/{competitor_id}", response_model=list[SnapshotResponse])
async def list_snapshots(
    competitor_id: int,
    url: Optional[str] = Query(None, description="Filter by specific URL"),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    """List snapshot history for a competitor."""
    stmt = (
        select(Snapshot)
        .where(Snapshot.competitor_id == competitor_id)
        .order_by(Snapshot.created_at.desc())
        .limit(limit)
    )

    if url:
        stmt = stmt.where(Snapshot.url == url)

    result = await db.execute(stmt)
    snapshots = result.scalars().all()
    return [SnapshotResponse.model_validate(s) for s in snapshots]


@router.get("/{snapshot_id}", response_model=SnapshotResponse)
async def get_snapshot(
    snapshot_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific snapshot by ID."""
    snapshot = await db.get(Snapshot, snapshot_id)
    if not snapshot:
        raise HTTPException(status_code=404, detail="Snapshot not found")
    return SnapshotResponse.model_validate(snapshot)


@router.get("/{snapshot_id}/diff")
async def diff_snapshots(
    snapshot_id: int,
    compare_with: int = Query(..., description="ID of the snapshot to compare with"),
    db: AsyncSession = Depends(get_db),
):
    """Compare two snapshots and return diff analysis."""
    snapshot_new = await db.get(Snapshot, snapshot_id)
    snapshot_old = await db.get(Snapshot, compare_with)

    if not snapshot_new:
        raise HTTPException(status_code=404, detail=f"Snapshot {snapshot_id} not found")
    if not snapshot_old:
        raise HTTPException(status_code=404, detail=f"Snapshot {compare_with} not found")

    # Get diff stats
    diff_stats = change_detector.quick_diff_stats(
        old_content=snapshot_old.raw_content or "",
        new_content=snapshot_new.raw_content or "",
    )

    return {
        "snapshot_old": SnapshotResponse.model_validate(snapshot_old),
        "snapshot_new": SnapshotResponse.model_validate(snapshot_new),
        "diff_stats": diff_stats,
        "change_summary": snapshot_new.change_summary,
    }
