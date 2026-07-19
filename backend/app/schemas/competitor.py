"""
RivalWatch — Competitor Schemas

Pydantic models for competitor API requests and responses.
"""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field, HttpUrl


class CompetitorCreate(BaseModel):
    """Schema for creating a new competitor."""

    name: str = Field(..., min_length=1, max_length=255, description="Competitor company name")
    website: str = Field(..., description="Main website URL")
    description: Optional[str] = Field(None, description="Brief description of the competitor")
    logo_url: Optional[str] = Field(None, description="URL to competitor's logo image")
    industry: Optional[str] = Field(None, max_length=255, description="Industry/sector")
    monitoring_urls: list[str] = Field(
        default_factory=list,
        description="List of specific URLs to monitor (pricing pages, product pages, etc.)",
    )
    monitoring_frequency: str = Field(
        default="60",
        description="Monitoring frequency in minutes (e.g., '15', '60', '360', '1440')",
    )

    model_config = {"json_schema_extra": {
        "examples": [
            {
                "name": "Acme Corp",
                "website": "https://acme.com",
                "description": "Leading provider of widgets",
                "industry": "SaaS",
                "monitoring_urls": [
                    "https://acme.com/pricing",
                    "https://acme.com/products",
                ],
                "monitoring_frequency": "60",
            }
        ]
    }}


class CompetitorUpdate(BaseModel):
    """Schema for updating a competitor."""

    name: Optional[str] = Field(None, min_length=1, max_length=255)
    website: Optional[str] = None
    description: Optional[str] = None
    logo_url: Optional[str] = None
    industry: Optional[str] = None
    monitoring_urls: Optional[list[str]] = None
    monitoring_frequency: Optional[str] = None
    status: Optional[str] = Field(None, description="active, paused, or error")


class CompetitorResponse(BaseModel):
    """Schema for competitor response."""

    id: int
    name: str
    website: str
    description: Optional[str] = None
    logo_url: Optional[str] = None
    industry: Optional[str] = None
    monitoring_urls: list[str] = []
    monitoring_frequency: str
    status: str
    last_scanned_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    # Computed fields (populated by API)
    total_alerts: int = 0
    unread_alerts: int = 0
    total_snapshots: int = 0

    model_config = {"from_attributes": True}


class CompetitorListResponse(BaseModel):
    """Schema for paginated competitor list."""

    items: list[CompetitorResponse]
    total: int
    page: int = 1
    page_size: int = 20
