"""
RivalWatch — Competitors API

CRUD endpoints for managing monitored competitors.
"""

from __future__ import annotations

import re
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import HTMLResponse
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import get_db
from app.models.alert import Alert
from app.models.analysis import Analysis, AnalysisType
from app.models.competitor import Competitor, CompetitorStatus
from app.models.snapshot import Snapshot
from app.schemas.analysis import AnalysisResponse
from app.schemas.competitor import (
    CompetitorCreate,
    CompetitorListResponse,
    CompetitorResponse,
    CompetitorUpdate,
)
from app.services.ai_engine import ai_engine
from app.services.report_generator import report_generator
from app.services.scheduler import scheduler_service
from app.utils.helpers import get_logger

logger = get_logger(__name__)
router = APIRouter()

_PRICE_LINE_RE = re.compile(
    r"(?P<currency>[$€£₹]|USD|EUR|GBP|INR)\s*(?P<amount>\d[\d,]*(?:\.\d{1,2})?)\s*(?P<cycle>/\s*(?:mo|month|yr|year|user|seat)|per\s+(?:month|year|user))?",
    re.IGNORECASE,
)


def _extract_pricing_fallback(content: str, competitor_name: str) -> dict[str, Any]:
    """Regex-based pricing extractor used when no AI API key is configured."""
    plans: list[dict[str, Any]] = []
    seen: set[str] = set()
    for raw_line in content.splitlines():
        line = raw_line.strip()
        if not line or len(line) > 220:
            continue
        match = _PRICE_LINE_RE.search(line)
        if not match:
            continue
        price_str = f"{match.group('currency')}{match.group('amount')}{match.group('cycle') or ''}"
        if price_str in seen:
            continue
        seen.add(price_str)
        name_guess = line.split(match.group(0))[0].strip(" -:|•*")[:60] or f"Plan {len(plans) + 1}"
        cycle_raw = (match.group("cycle") or "").lower()
        billing_cycle = "yearly" if ("yr" in cycle_raw or "year" in cycle_raw) else "monthly" if ("mo" in cycle_raw or "month" in cycle_raw) else "unknown"
        plans.append(
            {
                "name": name_guess,
                "price": price_str,
                "billing_cycle": billing_cycle,
                "features": [line[:140]],
                "target_audience": "Extracted via heuristic parser",
            }
        )
        if len(plans) >= 8:
            break

    lower = content.lower()
    return {
        "plans": plans,
        "pricing_model": "freemium" if "free plan" in lower or "free tier" in lower else "subscription" if plans else "unknown",
        "has_free_tier": ("free plan" in lower or "free tier" in lower or "$0" in lower),
        "has_enterprise_plan": "enterprise" in lower,
        "notable_observations": (
            f"Extracted {len(plans)} pricing point(s) for {competitor_name} using non-AI pattern matching. "
            "Add an AI API key in .env for deeper plan feature extraction."
            if plans
            else f"No explicit prices detected in the latest snapshot for {competitor_name}. Add a /pricing URL or configure an AI API key."
        ),
        "currency": "USD" if "$" in content else "EUR" if "€" in content else "GBP" if "£" in content else "INR" if "₹" in content else "UNKNOWN",
        "model_used": "heuristic_fallback",
        "tokens_used": 0,
    }


def _generate_swot_fallback(
    competitor: Competitor,
    alerts: list[Alert],
    snapshots: list[Snapshot],
) -> dict[str, Any]:
    """Deterministic SWOT summary used when no AI API key is configured."""
    alert_types = [a.alert_type.value if hasattr(a.alert_type, "value") else str(a.alert_type) for a in alerts]
    price_alerts = alert_types.count("price_change")
    feature_alerts = alert_types.count("new_feature") + alert_types.count("new_product")

    strengths = [f"Active web presence monitored across {len(competitor.monitoring_urls or [competitor.website])} URL(s)."]
    if feature_alerts:
        strengths.append(f"Visible product momentum ({feature_alerts} recent feature/product alert(s)).")
    weaknesses = [
        "Limited historical data — configure an AI API key in .env for deeper positioning analysis."
        if len(snapshots) < 3
        else f"Frequent content churn ({len(alerts)} alerts logged) may indicate messaging instability."
    ]
    opportunities = [
        f"Monitor {competitor.name}'s pricing positioning for counter-offers."
        if price_alerts
        else f"Track {competitor.name}'s pricing & changelog pages to catch launches early."
    ]
    threats = [
        f"{price_alerts} recent pricing-related change(s) detected."
        if price_alerts
        else f"Ongoing monitoring active ({competitor.monitoring_frequency}m cadence) for competitive moves."
    ]
    return {
        "strengths": strengths,
        "weaknesses": weaknesses,
        "opportunities": opportunities,
        "threats": threats,
        "summary": (
            f"Baseline SWOT for {competitor.name} built from {len(snapshots)} snapshot(s) and "
            f"{len(alerts)} alert(s) without an AI key."
        ),
        "model_used": "heuristic_fallback",
        "tokens_used": 0,
    }


async def _get_competitor_counts(
    db: AsyncSession, competitor_ids: list[int]
) -> tuple[dict[int, int], dict[int, int], dict[int, int]]:
    if not competitor_ids:
        return {}, {}, {}

    alert_rows = (
        await db.execute(
            select(Alert.competitor_id, func.count(Alert.id))
            .where(Alert.competitor_id.in_(competitor_ids))
            .group_by(Alert.competitor_id)
        )
    ).all()
    unread_rows = (
        await db.execute(
            select(Alert.competitor_id, func.count(Alert.id))
            .where(Alert.competitor_id.in_(competitor_ids), Alert.is_read.is_(False))
            .group_by(Alert.competitor_id)
        )
    ).all()
    snapshot_rows = (
        await db.execute(
            select(Snapshot.competitor_id, func.count(Snapshot.id))
            .where(Snapshot.competitor_id.in_(competitor_ids))
            .group_by(Snapshot.competitor_id)
        )
    ).all()

    return (
        {cid: count for cid, count in alert_rows},
        {cid: count for cid, count in unread_rows},
        {cid: count for cid, count in snapshot_rows},
    )


def _serialize_competitor(
    comp: Competitor,
    total_alerts: int = 0,
    unread_alerts: int = 0,
    total_snapshots: int = 0,
) -> CompetitorResponse:
    resp: CompetitorResponse = CompetitorResponse.model_validate(comp)
    resp.total_alerts = total_alerts
    resp.unread_alerts = unread_alerts
    resp.total_snapshots = total_snapshots
    resp.monitoring_urls = list(comp.monitoring_urls or []) if isinstance(comp.monitoring_urls, list) else []
    return resp


@router.get("", response_model=CompetitorListResponse)
async def list_competitors(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    status: str | None = Query(None, description="Filter by status: active, paused, error"),
    search: str | None = Query(None, description="Search by name"),
    db: AsyncSession = Depends(get_db),
):
    """List all monitored competitors with pagination."""
    stmt = select(Competitor)

    if status:
        try:
            stmt = stmt.where(Competitor.status == CompetitorStatus(status))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status filter") from None

    if search:
        stmt = stmt.where(Competitor.name.ilike(f"%{search}%"))

    count_stmt = select(func.count()).select_from(stmt.subquery())
    total = (await db.execute(count_stmt)).scalar() or 0

    stmt = stmt.order_by(Competitor.created_at.desc())
    stmt = stmt.offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(stmt)
    competitors = result.scalars().all()

    comp_ids = [c.id for c in competitors]
    alert_counts, unread_counts, snapshot_counts = await _get_competitor_counts(db, comp_ids)

    items = [
        _serialize_competitor(
            comp,
            total_alerts=alert_counts.get(comp.id, 0),
            unread_alerts=unread_counts.get(comp.id, 0),
            total_snapshots=snapshot_counts.get(comp.id, 0),
        )
        for comp in competitors
    ]

    return CompetitorListResponse(items=items, total=total, page=page, page_size=page_size)


@router.get("/{competitor_id}", response_model=CompetitorResponse)
async def get_competitor(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Get a specific competitor by ID."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    alert_counts, unread_counts, snapshot_counts = await _get_competitor_counts(db, [competitor.id])
    return _serialize_competitor(
        competitor,
        total_alerts=alert_counts.get(competitor.id, 0),
        unread_alerts=unread_counts.get(competitor.id, 0),
        total_snapshots=snapshot_counts.get(competitor.id, 0),
    )


@router.post("", response_model=CompetitorResponse, status_code=201)
async def create_competitor(
    data: CompetitorCreate,
    db: AsyncSession = Depends(get_db),
):
    """Add a new competitor to monitor."""
    competitor = Competitor(
        name=data.name,
        website=data.website,
        description=data.description,
        logo_url=data.logo_url,
        industry=data.industry,
        monitoring_urls=data.monitoring_urls,
        monitoring_frequency=data.monitoring_frequency,
    )
    db.add(competitor)
    await db.flush()
    await db.refresh(competitor)

    scheduler_service.add_competitor_job(competitor)
    await db.commit()

    if settings.auto_scan_on_create:
        scheduler_service.trigger_scan_background(competitor.id)

    logger.info(f"Created competitor: {competitor.name} (id={competitor.id})")
    return _serialize_competitor(competitor)


@router.put("/{competitor_id}", response_model=CompetitorResponse)
async def update_competitor(
    competitor_id: int,
    data: CompetitorUpdate,
    db: AsyncSession = Depends(get_db),
):
    """Update a competitor's settings."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    update_data = data.model_dump(exclude_unset=True)
    if "status" in update_data:
        try:
            update_data["status"] = CompetitorStatus(update_data["status"])
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid status value") from None

    for field, value in update_data.items():
        setattr(competitor, field, value)

    await db.flush()
    await db.refresh(competitor)

    if competitor.status == CompetitorStatus.ACTIVE:
        scheduler_service.update_competitor_job(competitor)
    else:
        scheduler_service.remove_competitor_job(competitor.id)

    logger.info(f"Updated competitor: {competitor.name} (id={competitor.id})")
    alert_counts, unread_counts, snapshot_counts = await _get_competitor_counts(db, [competitor.id])
    return _serialize_competitor(
        competitor,
        total_alerts=alert_counts.get(competitor.id, 0),
        unread_alerts=unread_counts.get(competitor.id, 0),
        total_snapshots=snapshot_counts.get(competitor.id, 0),
    )


@router.delete("/{competitor_id}", status_code=204)
async def delete_competitor(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Delete a competitor and all associated data."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    scheduler_service.remove_competitor_job(competitor.id)
    await db.delete(competitor)
    logger.info(f"Deleted competitor: {competitor.name} (id={competitor.id})")


@router.post("/{competitor_id}/scan")
async def trigger_scan(
    competitor_id: int,
    wait: bool = Query(True, description="Wait for scan completion before responding"),
    db: AsyncSession = Depends(get_db),
):
    """Manually trigger an immediate scan for a competitor."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    if not wait:
        started = scheduler_service.trigger_scan_background(competitor_id)
        return {
            "message": (
                f"Scan started in background for {competitor.name}"
                if started
                else f"Scan already running for {competitor.name}"
            ),
            "status": "started" if started else "running",
        }

    result = await scheduler_service.trigger_scan(competitor_id)
    return {"message": f"Scan completed for {competitor.name}", "result": result}


@router.get("/{competitor_id}/scan-status")
async def get_scan_status(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Check whether a competitor scan is running and its latest result."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    return {
        "competitor_id": competitor_id,
        "running": scheduler_service.is_scanning(competitor_id),
        "last_result": scheduler_service.get_last_scan_result(competitor_id),
        "last_scanned_at": competitor.last_scanned_at.isoformat() if competitor.last_scanned_at else None,
    }


@router.get("/{competitor_id}/report", response_class=HTMLResponse)
async def competitor_report(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Generate a downloadable HTML intelligence report for a competitor."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    alerts_result = await db.execute(
        select(Alert)
        .where(Alert.competitor_id == competitor_id)
        .order_by(Alert.created_at.desc())
        .limit(25)
    )
    alerts = alerts_result.scalars().all()

    report_html = report_generator.generate_html(
        title=f"{competitor.name} — Competitive Report",
        competitors=[
            {
                "name": competitor.name,
                "website": competitor.website,
                "industry": competitor.industry,
                "recent_alerts": [
                    {
                        "priority": a.priority.value if hasattr(a.priority, "value") else a.priority,
                        "alert_type": a.alert_type.value if hasattr(a.alert_type, "value") else a.alert_type,
                        "summary": a.summary,
                        "created_at": a.created_at.strftime("%Y-%m-%d %H:%M UTC"),
                    }
                    for a in alerts
                ],
            }
        ],
    )
    return HTMLResponse(content=report_html)


@router.get("/{competitor_id}/analyses", response_model=list[AnalysisResponse])
async def list_competitor_analyses(
    competitor_id: int,
    analysis_type: str | None = Query(None, description="Optional filter: pricing_analysis, swot_analysis"),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    """List saved AI/heuristic analyses for a competitor."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    stmt = (
        select(Analysis)
        .where(Analysis.competitor_id == competitor_id)
        .order_by(Analysis.created_at.desc())
        .limit(limit)
    )
    if analysis_type:
        try:
            stmt = stmt.where(Analysis.analysis_type == AnalysisType(analysis_type))
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid analysis_type filter") from None

    rows = (await db.execute(stmt)).scalars().all()
    return [AnalysisResponse.model_validate(row) for row in rows]


@router.post("/{competitor_id}/analyze/pricing", response_model=AnalysisResponse)
async def analyze_competitor_pricing(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Extract structured pricing tiers from the competitor's latest snapshot."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    snapshots = (
        await db.execute(
            select(Snapshot)
            .where(Snapshot.competitor_id == competitor_id)
            .order_by(Snapshot.created_at.desc())
            .limit(10)
        )
    ).scalars().all()
    if not snapshots:
        raise HTTPException(
            status_code=400,
            detail="No snapshots captured yet. Run a scan first before extracting pricing.",
        )

    pricing_snap = next((s for s in snapshots if "pric" in s.url.lower()), snapshots[0])
    content = pricing_snap.raw_content or ""

    if ai_engine.is_configured():
        try:
            result = await ai_engine.analyze_pricing(content, competitor.name)
        except Exception as exc:
            logger.warning(f"AI pricing extraction failed, using fallback: {exc}")
            result = _extract_pricing_fallback(content, competitor.name)
    else:
        result = _extract_pricing_fallback(content, competitor.name)

    analysis = Analysis(
        competitor_id=competitor.id,
        analysis_type=AnalysisType.PRICING_ANALYSIS,
        title=f"Pricing Analysis — {competitor.name}",
        summary=str(result.get("notable_observations", "")),
        result=result,
        model_used=str(result.get("model_used", "heuristic_fallback")),
        tokens_used=int(result.get("tokens_used", 0) or 0),
    )
    db.add(analysis)
    await db.flush()
    await db.refresh(analysis)
    return AnalysisResponse.model_validate(analysis)


@router.post("/{competitor_id}/analyze/swot", response_model=AnalysisResponse)
async def analyze_competitor_swot(
    competitor_id: int,
    db: AsyncSession = Depends(get_db),
):
    """Generate and persist a SWOT analysis for a competitor."""
    competitor = await db.get(Competitor, competitor_id)
    if not competitor:
        raise HTTPException(status_code=404, detail="Competitor not found")

    alerts = (
        await db.execute(
            select(Alert)
            .where(Alert.competitor_id == competitor_id)
            .order_by(Alert.created_at.desc())
            .limit(15)
        )
    ).scalars().all()
    snapshots = (
        await db.execute(
            select(Snapshot)
            .where(Snapshot.competitor_id == competitor_id)
            .order_by(Snapshot.created_at.desc())
            .limit(5)
        )
    ).scalars().all()

    if ai_engine.is_configured():
        payload = {
            "name": competitor.name,
            "website": competitor.website,
            "industry": competitor.industry,
            "description": competitor.description,
            "recent_alerts": [
                {
                    "type": a.alert_type.value if hasattr(a.alert_type, "value") else str(a.alert_type),
                    "priority": a.priority.value if hasattr(a.priority, "value") else str(a.priority),
                    "title": a.title,
                    "summary": a.summary,
                }
                for a in alerts
            ],
            "snapshot_previews": [
                {"url": s.url, "title": s.page_title, "preview": (s.raw_content or "")[:600]}
                for s in snapshots
            ],
        }
        try:
            result = await ai_engine.generate_swot(payload)
        except Exception as exc:
            logger.warning(f"AI SWOT generation failed, using fallback: {exc}")
            result = _generate_swot_fallback(competitor, list(alerts), list(snapshots))
    else:
        result = _generate_swot_fallback(competitor, list(alerts), list(snapshots))

    analysis = Analysis(
        competitor_id=competitor.id,
        analysis_type=AnalysisType.SWOT_ANALYSIS,
        title=f"SWOT Analysis — {competitor.name}",
        summary=str(result.get("summary", "")),
        result=result,
        model_used=str(result.get("model_used", "heuristic_fallback")),
        tokens_used=int(result.get("tokens_used", 0) or 0),
    )
    db.add(analysis)
    await db.flush()
    await db.refresh(analysis)
    return AnalysisResponse.model_validate(analysis)
