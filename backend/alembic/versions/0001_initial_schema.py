"""Initial RivalWatch schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-27
"""

from __future__ import annotations

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0001_initial_schema"
down_revision: str | None = None
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "competitors",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("website", sa.String(length=2048), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("logo_url", sa.String(length=2048), nullable=True),
        sa.Column("industry", sa.String(length=255), nullable=True),
        sa.Column("monitoring_urls", sa.JSON(), nullable=True),
        sa.Column("monitoring_frequency", sa.String(length=50), nullable=False),
        sa.Column("status", sa.Enum("ACTIVE", "PAUSED", "ERROR", name="competitorstatus"), nullable=False),
        sa.Column("last_scanned_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_competitors_name", "competitors", ["name"], unique=False)

    op.create_table(
        "snapshots",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("competitor_id", sa.Integer(), nullable=False),
        sa.Column("url", sa.String(length=2048), nullable=False),
        sa.Column("content_hash", sa.String(length=64), nullable=False),
        sa.Column("raw_content", sa.Text(), nullable=True),
        sa.Column("extracted_data", sa.JSON(), nullable=True),
        sa.Column("page_title", sa.String(length=1024), nullable=True),
        sa.Column("has_changes", sa.Boolean(), nullable=False),
        sa.Column("change_summary", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["competitor_id"], ["competitors.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_snapshots_competitor_id", "snapshots", ["competitor_id"], unique=False)
    op.create_index("ix_snapshots_content_hash", "snapshots", ["content_hash"], unique=False)

    op.create_table(
        "alerts",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("competitor_id", sa.Integer(), nullable=False),
        sa.Column(
            "alert_type",
            sa.Enum(
                "PRICE_CHANGE",
                "NEW_PRODUCT",
                "OFFER_LAUNCHED",
                "CONTENT_UPDATE",
                "NEW_FEATURE",
                "HIRING_SIGNAL",
                "NEWS_MENTION",
                "REVIEW_TREND",
                "APP_UPDATE",
                "SEC_FILING",
                "SOCIAL_MEDIA",
                "GENERAL",
                name="alerttype",
            ),
            nullable=False,
        ),
        sa.Column(
            "priority",
            sa.Enum("CRITICAL", "HIGH", "MEDIUM", "LOW", name="alertpriority"),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("source_url", sa.String(length=2048), nullable=True),
        sa.Column("is_read", sa.Boolean(), nullable=False),
        sa.Column("is_notified", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["competitor_id"], ["competitors.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_alerts_competitor_id", "alerts", ["competitor_id"], unique=False)
    op.create_index("ix_alerts_is_read", "alerts", ["is_read"], unique=False)

    op.create_table(
        "analyses",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("competitor_id", sa.Integer(), nullable=False),
        sa.Column(
            "analysis_type",
            sa.Enum(
                "CHANGE_SUMMARY",
                "PRICING_ANALYSIS",
                "PRODUCT_COMPARISON",
                "SWOT_ANALYSIS",
                "SENTIMENT_ANALYSIS",
                "MARKET_POSITION",
                "COMPETITIVE_INTEL",
                name="analysistype",
            ),
            nullable=False,
        ),
        sa.Column("title", sa.String(length=500), nullable=False),
        sa.Column("summary", sa.Text(), nullable=True),
        sa.Column("result", sa.JSON(), nullable=True),
        sa.Column("model_used", sa.String(length=100), nullable=True),
        sa.Column("tokens_used", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["competitor_id"], ["competitors.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_analyses_competitor_id", "analyses", ["competitor_id"], unique=False)


def downgrade() -> None:
    op.drop_table("analyses")
    op.drop_table("alerts")
    op.drop_table("snapshots")
    op.drop_table("competitors")
