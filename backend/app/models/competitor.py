"""
RivalWatch — Competitor Model

Stores information about monitored competitors.
"""

from __future__ import annotations

import enum
from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, Enum, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class CompetitorStatus(str, enum.Enum):
    """Status of competitor monitoring."""

    ACTIVE = "active"
    PAUSED = "paused"
    ERROR = "error"


class Competitor(Base):
    """A business competitor being monitored."""

    __tablename__ = "competitors"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    website: Mapped[str] = mapped_column(String(2048), nullable=False)
    description: Mapped[str | None] = mapped_column(Text, nullable=True)
    logo_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)
    industry: Mapped[str | None] = mapped_column(String(255), nullable=True)

    # URLs to monitor (stored as JSON array)
    monitoring_urls: Mapped[dict | None] = mapped_column(JSON, nullable=True, default=list)

    # Monitoring configuration
    monitoring_frequency: Mapped[str] = mapped_column(
        String(50), nullable=False, default="60"  # minutes
    )
    status: Mapped[CompetitorStatus] = mapped_column(
        Enum(CompetitorStatus), nullable=False, default=CompetitorStatus.ACTIVE
    )

    # Metadata
    last_scanned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(UTC),
        onupdate=lambda: datetime.now(UTC),
    )

    # Relationships
    snapshots = relationship("Snapshot", back_populates="competitor", cascade="all, delete-orphan")
    alerts = relationship("Alert", back_populates="competitor", cascade="all, delete-orphan")
    analyses = relationship("Analysis", back_populates="competitor", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Competitor(id={self.id}, name='{self.name}')>"
