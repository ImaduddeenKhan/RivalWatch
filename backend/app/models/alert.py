"""
RivalWatch — Alert Model

Stores notifications about competitor changes.
"""

from __future__ import annotations

import enum
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import Boolean, DateTime, Enum, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AlertPriority(str, enum.Enum):
    """Priority level of an alert."""

    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"


class AlertType(str, enum.Enum):
    """Type of competitor change detected."""

    PRICE_CHANGE = "price_change"
    NEW_PRODUCT = "new_product"
    OFFER_LAUNCHED = "offer_launched"
    CONTENT_UPDATE = "content_update"
    NEW_FEATURE = "new_feature"
    HIRING_SIGNAL = "hiring_signal"
    NEWS_MENTION = "news_mention"
    REVIEW_TREND = "review_trend"
    APP_UPDATE = "app_update"
    SEC_FILING = "sec_filing"
    SOCIAL_MEDIA = "social_media"
    GENERAL = "general"


class Alert(Base):
    """An alert about a detected competitor change."""

    __tablename__ = "alerts"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    competitor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("competitors.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Alert content
    alert_type: Mapped[AlertType] = mapped_column(
        Enum(AlertType), nullable=False, default=AlertType.GENERAL
    )
    priority: Mapped[AlertPriority] = mapped_column(
        Enum(AlertPriority), nullable=False, default=AlertPriority.MEDIUM
    )
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    details: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    source_url: Mapped[Optional[str]] = mapped_column(String(2048), nullable=True)

    # Status
    is_read: Mapped[bool] = mapped_column(Boolean, default=False, index=True)
    is_notified: Mapped[bool] = mapped_column(Boolean, default=False)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    competitor = relationship("Competitor", back_populates="alerts")

    def __repr__(self) -> str:
        return f"<Alert(id={self.id}, type='{self.alert_type}', priority='{self.priority}')>"
