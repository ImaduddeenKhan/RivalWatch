"""
RivalWatch — Competitor Schemas

Pydantic models for competitor API requests and responses.
"""

from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator

from app.utils.helpers import validate_http_url


def _validate_frequency(value: str) -> str:
    try:
        minutes = int(value)
    except (TypeError, ValueError) as exc:
        raise ValueError("monitoring_frequency must be an integer number of minutes") from exc
    if minutes < 5 or minutes > 10080:
        raise ValueError("monitoring_frequency must be between 5 and 10080 minutes")
    return str(minutes)


class CompetitorCreate(BaseModel):
    """Schema for creating a new competitor."""

    name: str = Field(..., min_length=1, max_length=255, description="Competitor company name")
    website: str = Field(..., description="Main website URL")
    description: str | None = Field(None, description="Brief description of the competitor")
    logo_url: str | None = Field(None, description="URL to competitor's logo image")
    industry: str | None = Field(None, max_length=255, description="Industry/sector")
    monitoring_urls: list[str] = Field(
        default_factory=list,
        description="List of specific URLs to monitor (pricing pages, product pages, etc.)",
    )
    monitoring_frequency: str = Field(
        default="60",
        description="Monitoring frequency in minutes (e.g., '15', '60', '360', '1440')",
    )

    @field_validator("website")
    @classmethod
    def check_website(cls, value: str) -> str:
        return validate_http_url(value)

    @field_validator("logo_url")
    @classmethod
    def check_logo_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return validate_http_url(value)

    @field_validator("monitoring_urls")
    @classmethod
    def check_monitoring_urls(cls, values: list[str]) -> list[str]:
        cleaned: list[str] = []
        for url in values:
            if url.strip():
                normalized = validate_http_url(url)
                if normalized not in cleaned:
                    cleaned.append(normalized)
        return cleaned

    @field_validator("monitoring_frequency")
    @classmethod
    def check_frequency(cls, value: str) -> str:
        return _validate_frequency(value)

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

    name: str | None = Field(None, min_length=1, max_length=255)
    website: str | None = None
    description: str | None = None
    logo_url: str | None = None
    industry: str | None = None
    monitoring_urls: list[str] | None = None
    monitoring_frequency: str | None = None
    status: str | None = Field(None, description="active, paused, or error")

    @field_validator("website")
    @classmethod
    def check_website(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return validate_http_url(value)

    @field_validator("logo_url")
    @classmethod
    def check_logo_url(cls, value: str | None) -> str | None:
        if value is None or not value.strip():
            return None
        return validate_http_url(value)

    @field_validator("monitoring_urls")
    @classmethod
    def check_monitoring_urls(cls, values: list[str] | None) -> list[str] | None:
        if values is None:
            return None
        cleaned: list[str] = []
        for url in values:
            if url.strip():
                normalized = validate_http_url(url)
                if normalized not in cleaned:
                    cleaned.append(normalized)
        return cleaned

    @field_validator("monitoring_frequency")
    @classmethod
    def check_frequency(cls, value: str | None) -> str | None:
        if value is None:
            return None
        return _validate_frequency(value)


class CompetitorResponse(BaseModel):
    """Schema for competitor response."""

    id: int
    name: str
    website: str
    description: str | None = None
    logo_url: str | None = None
    industry: str | None = None
    monitoring_urls: list[str] = []
    monitoring_frequency: str
    status: str
    last_scanned_at: datetime | None = None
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
