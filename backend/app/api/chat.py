"""
RivalWatch — AI Chat API

Natural language interface for asking questions about competitors.
"""

from __future__ import annotations

import json

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.alert import Alert
from app.models.competitor import Competitor
from app.models.snapshot import Snapshot
from app.schemas.analysis import ChatRequest, ChatResponse
from app.services.ai_engine import ai_engine

router = APIRouter()


@router.post("", response_model=ChatResponse)
async def chat_with_ai(
    request: ChatRequest,
    db: AsyncSession = Depends(get_db),
):
    """
    Ask questions about competitors in natural language.

    Examples:
    - "What pricing changes did Acme make this month?"
    - "Compare all my competitors' latest strategies"
    - "Which competitor is most active right now?"
    """
    # Build context from database
    context_parts = []

    if request.competitor_id:
        # Scope to specific competitor
        competitor = await db.get(Competitor, request.competitor_id)
        if competitor:
            context_parts.append(f"Competitor: {competitor.name} ({competitor.website})")
            context_parts.append(f"Industry: {competitor.industry or 'N/A'}")

            # Recent alerts
            stmt = (
                select(Alert)
                .where(Alert.competitor_id == competitor.id)
                .order_by(Alert.created_at.desc())
                .limit(10)
            )
            result = await db.execute(stmt)
            alerts = result.scalars().all()
            if alerts:
                context_parts.append("\nRecent Alerts:")
                for a in alerts:
                    context_parts.append(
                        f"  - [{a.priority.value if hasattr(a.priority, 'value') else a.priority}] "
                        f"{a.title}: {a.summary} ({a.created_at.strftime('%Y-%m-%d')})"
                    )

            # Latest snapshot
            stmt = (
                select(Snapshot)
                .where(Snapshot.competitor_id == competitor.id)
                .order_by(Snapshot.created_at.desc())
                .limit(3)
            )
            result = await db.execute(stmt)
            snapshots = result.scalars().all()
            if snapshots:
                context_parts.append("\nLatest Page Data:")
                for s in snapshots:
                    content_preview = (s.raw_content or "")[:500]
                    context_parts.append(
                        f"  URL: {s.url} (captured {s.created_at.strftime('%Y-%m-%d')})"
                    )
                    if content_preview:
                        context_parts.append(f"  Content preview: {content_preview}")
    else:
        # General context: all competitors
        stmt = select(Competitor).order_by(Competitor.name)
        result = await db.execute(stmt)
        competitors = result.scalars().all()

        if competitors:
            context_parts.append("Monitored Competitors:")
            for c in competitors:
                context_parts.append(
                    f"  - {c.name} ({c.website}) — Status: "
                    f"{c.status.value if hasattr(c.status, 'value') else c.status}"
                )

        # Recent alerts across all competitors
        stmt = select(Alert).order_by(Alert.created_at.desc()).limit(20)
        result = await db.execute(stmt)
        alerts = result.scalars().all()
        if alerts:
            context_parts.append("\nRecent Alerts Across All Competitors:")
            for a in alerts:
                comp = await db.get(Competitor, a.competitor_id)
                comp_name = comp.name if comp else "Unknown"
                context_parts.append(
                    f"  - [{comp_name}] [{a.priority.value if hasattr(a.priority, 'value') else a.priority}] "
                    f"{a.title} ({a.created_at.strftime('%Y-%m-%d')})"
                )

    context = "\n".join(context_parts) if context_parts else "No competitor data available yet."

    # Ask AI
    response_text, model_used = await ai_engine.chat(
        message=request.message,
        context=context,
    )

    sources = []
    if request.competitor_id:
        competitor = await db.get(Competitor, request.competitor_id)
        if competitor:
            sources.append(competitor.website)

    return ChatResponse(
        response=response_text,
        sources=sources,
        model_used=model_used,
    )
