"""
RivalWatch — Snapshot Model

Stores point-in-time captures of competitor pages.
"""

from __future__ import annotations

from datetime import UTC, datetime

from sqlalchemy import JSON, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class Snapshot(Base):
    """A point-in-time capture of a competitor's web page."""

    __tablename__ = "snapshots"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    competitor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("competitors.id", ondelete="CASCADE"), nullable=False, index=True
    )
    url: Mapped[str] = mapped_column(String(2048), nullable=False)

    # Content
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    raw_content: Mapped[str | None] = mapped_column(Text, nullable=True)
    extracted_data: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    page_title: Mapped[str | None] = mapped_column(String(1024), nullable=True)

    # Change tracking
    has_changes: Mapped[bool] = mapped_column(default=False)
    change_summary: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(UTC)
    )

    # Relationships
    competitor = relationship("Competitor", back_populates="snapshots")

    def __repr__(self) -> str:
        return f"<Snapshot(id={self.id}, competitor_id={self.competitor_id}, url='{self.url[:50]}')>"
