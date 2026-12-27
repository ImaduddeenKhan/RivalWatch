"""
RivalWatch — Analysis Schemas

Pydantic models for AI analysis API responses.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from pydantic import BaseModel


class AnalysisResponse(BaseModel):
    """Schema for analysis response."""

    id: int
    competitor_id: int
    analysis_type: str
    title: str
    summary: str | None = None
    result: dict[str, Any] | None = None
    model_used: str | None = None
    tokens_used: int | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatRequest(BaseModel):
    """Schema for AI chat request."""

    message: str
    competitor_id: int | None = None  # Optional: scope to specific competitor
    history: list[dict[str, str]] = []  # Optional: prior turns [{role, content}]


class ChatResponse(BaseModel):
    """Schema for AI chat response."""

    response: str
    sources: list[str] = []
    model_used: str = ""
