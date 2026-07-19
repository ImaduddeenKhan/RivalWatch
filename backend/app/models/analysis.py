"""
RivalWatch — Analysis Model

Stores AI-generated analysis results for competitors.
"""

from __future__ import annotations

import enum
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, String, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.database import Base


class AnalysisType(str, enum.Enum):
    """Type of AI analysis performed."""

    CHANGE_SUMMARY = "change_summary"
    PRICING_ANALYSIS = "pricing_analysis"
    PRODUCT_COMPARISON = "product_comparison"
    SWOT_ANALYSIS = "swot_analysis"
    SENTIMENT_ANALYSIS = "sentiment_analysis"
    MARKET_POSITION = "market_position"
    COMPETITIVE_INTEL = "competitive_intel"


class Analysis(Base):
    """AI-generated analysis result for a competitor."""

    __tablename__ = "analyses"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    competitor_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("competitors.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Analysis content
    analysis_type: Mapped[AnalysisType] = mapped_column(Enum(AnalysisType), nullable=False)
    title: Mapped[str] = mapped_column(String(500), nullable=False)
    summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    result: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # AI metadata
    model_used: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    # Metadata
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, default=lambda: datetime.now(timezone.utc)
    )

    # Relationships
    competitor = relationship("Competitor", back_populates="analyses")

    def __repr__(self) -> str:
        return f"<Analysis(id={self.id}, type='{self.analysis_type}')>"
