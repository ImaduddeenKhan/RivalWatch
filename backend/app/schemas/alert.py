"""
RivalWatch — Alert Schemas

Pydantic models for alert API responses.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class AlertResponse(BaseModel):
    """Schema for alert response."""

    id: int
    competitor_id: int
    competitor_name: str = ""
    alert_type: str
    priority: str
    title: str
    summary: str
    details: Optional[dict[str, Any]] = None
    source_url: Optional[str] = None
    is_read: bool = False
    is_notified: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


class AlertStatsResponse(BaseModel):
    """Schema for alert statistics."""

    total: int = 0
    unread: int = 0
    by_priority: dict[str, int] = {}
    by_type: dict[str, int] = {}
    last_24h: int = 0
    last_7d: int = 0
