"""
RivalWatch — AI Chat API

Natural language interface for asking questions about competitors.
"""

from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException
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
    """Ask questions about competitors in natural language."""
    if not ai_engine.is_configured():
        raise HTTPException(
            status_code=503,
            detail=(
                f"AI provider '{ai_engine.provider}' is not configured yet. "
                "Copy .env.example to .env and add your API key (OpenAI, Anthropic, Gemini, or Ollama)."
            ),
        )

    context_parts = []
    sources = []

    if request.competitor_id:
        competitor = await db.get(Competitor, request.competitor_id)
        if competitor:
            sources.append(competitor.website)
            context_parts.append(f"Competitor: {competitor.name} ({competitor.website})")
            context_parts.append(f"Industry: {competitor.industry or 'N/A'}")

            alerts = (
                await db.execute(
                    select(Alert)
                    .where(Alert.competitor_id == competitor.id)
                    .order_by(Alert.created_at.desc())
                    .limit(10)
                )
            ).scalars().all()
            if alerts:
                context_parts.append("\nRecent Alerts:")
                for a in alerts:
                    prio = a.priority.value if hasattr(a.priority, "value") else a.priority
                    context_parts.append(
                        f"  - [{prio}] {a.title}: {a.summary} ({a.created_at.strftime('%Y-%m-%d')})"
                    )

            snapshots = (
                await db.execute(
                    select(Snapshot)
                    .where(Snapshot.competitor_id == competitor.id)
                    .order_by(Snapshot.created_at.desc())
                    .limit(3)
                )
            ).scalars().all()
            if snapshots:
                context_parts.append("\nLatest Page Data:")
                for s in snapshots:
                    content_preview = (s.raw_content or "")[:800]
                    context_parts.append(
                        f"  URL: {s.url} (captured {s.created_at.strftime('%Y-%m-%d')})"
                    )
                    if content_preview:
                        context_parts.append(f"  Content preview: {content_preview}")
    else:
        competitors = (await db.execute(select(Competitor).order_by(Competitor.name))).scalars().all()
        comp_names = {c.id: c.name for c in competitors}

        if competitors:
            context_parts.append("Monitored Competitors:")
            for c in competitors:
                status_val = c.status.value if hasattr(c.status, "value") else c.status
                context_parts.append(f"  - {c.name} ({c.website}) — Status: {status_val}")

        alerts = (
            await db.execute(select(Alert).order_by(Alert.created_at.desc()).limit(20))
        ).scalars().all()
        if alerts:
            context_parts.append("\nRecent Alerts Across All Competitors:")
            for a in alerts:
                comp_name = comp_names.get(a.competitor_id, "Unknown")
                prio = a.priority.value if hasattr(a.priority, "value") else a.priority
                context_parts.append(
                    f"  - [{comp_name}] [{prio}] {a.title} ({a.created_at.strftime('%Y-%m-%d')})"
                )

    context = "\n".join(context_parts) if context_parts else "No competitor data available yet."

    try:
        response_text, model_used = await ai_engine.chat(
            message=request.message,
            context=context,
            history=request.history,
        )
    except Exception as exc:
        raise HTTPException(
            status_code=502,
            detail=f"AI provider error ({ai_engine.model}): {exc}",
        ) from exc

    return ChatResponse(
        response=response_text,
        sources=sources,
        model_used=model_used,
    )
