"""
RivalWatch — Analysis Schemas

Pydantic models for AI analysis API responses.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel


class AnalysisResponse(BaseModel):
    """Schema for analysis response."""

    id: int
    competitor_id: int
    analysis_type: str
    title: str
    summary: Optional[str] = None
    result: Optional[dict[str, Any]] = None
    model_used: Optional[str] = None
    tokens_used: Optional[int] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatRequest(BaseModel):
    """Schema for AI chat request."""

    message: str
    competitor_id: Optional[int] = None  # Optional: scope to specific competitor


class ChatResponse(BaseModel):
    """Schema for AI chat response."""

    response: str
    sources: list[str] = []
    model_used: str = ""
