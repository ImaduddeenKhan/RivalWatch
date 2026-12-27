"""
RivalWatch — Snapshot Schemas

Pydantic models for snapshot API responses.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class SnapshotResponse(BaseModel):
    """Schema for snapshot response."""

    id: int
    competitor_id: int
    url: str
    content_hash: str
    page_title: str | None = None
    extracted_data: dict[str, Any] | None = None
    has_changes: bool = False
    change_summary: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class SnapshotDiffResponse(BaseModel):
    """Schema for comparing two snapshots."""

    snapshot_old: SnapshotResponse
    snapshot_new: SnapshotResponse
    changes: list[ChangeItem] = []
    ai_summary: str | None = None


class ChangeItem(BaseModel):
    """A single change detected between snapshots."""

    field: str
    old_value: str | None = None
    new_value: str | None = None
    change_type: str  # added, removed, modified
    significance: str = "medium"  # low, medium, high, critical


# Fix forward reference
SnapshotDiffResponse.model_rebuild()
