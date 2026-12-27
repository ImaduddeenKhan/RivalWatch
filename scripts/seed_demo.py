#!/usr/bin/env python3
"""
RivalWatch — Demo Data Seeder

Populates sample competitors, snapshots (with a realistic pricing diff),
prioritized alerts, and pricing/SWOT analyses so new users can explore
every dashboard feature immediately.

Usage (from repository root):
    backend\\.venv\\Scripts\\python.exe scripts/seed_demo.py   # Windows
    backend/.venv/bin/python scripts/seed_demo.py              # macOS/Linux
"""

from __future__ import annotations

import asyncio
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND_DIR = ROOT / "backend"
sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select  # noqa: E402

from app.database import async_session_maker, init_db  # noqa: E402
from app.models.alert import Alert, AlertPriority, AlertType  # noqa: E402
from app.models.analysis import Analysis, AnalysisType  # noqa: E402
from app.models.competitor import Competitor, CompetitorStatus  # noqa: E402
from app.models.snapshot import Snapshot  # noqa: E402
from app.utils.helpers import content_hash  # noqa: E402


async def seed() -> None:
    await init_db()
    now = datetime.now(UTC)

    async with async_session_maker() as session:
        existing_names = {
            name for (name,) in (await session.execute(select(Competitor.name))).all()
        }

        if "NovaCloud" in existing_names:
            print("Demo data already seeded (found 'NovaCloud'). Skipping duplicates.")
            return

        nova = Competitor(
            name="NovaCloud",
            website="https://novacloud.example.com",
            description="Cloud developer platform competing on usage-based pricing and team seats.",
            industry="Developer Tools",
            monitoring_urls=[
                "https://novacloud.example.com/pricing",
                "https://novacloud.example.com/changelog",
            ],
            monitoring_frequency="60",
            status=CompetitorStatus.ACTIVE,
            last_scanned_at=now - timedelta(minutes=22),
            created_at=now - timedelta(days=10),
        )
        pulse = Competitor(
            name="PulseMetrics",
            website="https://pulsemetrics.example.com",
            description="Product analytics suite targeting B2B SaaS startups.",
            industry="Analytics SaaS",
            monitoring_urls=[
                "https://pulsemetrics.example.com/pricing",
                "https://pulsemetrics.example.com/features",
            ],
            monitoring_frequency="360",
            status=CompetitorStatus.ACTIVE,
            last_scanned_at=now - timedelta(hours=2),
            created_at=now - timedelta(days=7),
        )
        session.add_all([nova, pulse])
        await session.flush()

        old_pricing = (
            "# NovaCloud Pricing\n"
            "Starter Plan: $19/mo - 5 projects, community support\n"
            "Pro Plan: $49/mo - Unlimited projects, email support\n"
            "Enterprise Plan: $199/mo - SSO, SLA, dedicated support\n"
        )
        new_pricing = (
            "# NovaCloud Pricing\n"
            "Free Tier: $0/mo - 2 projects, community support\n"
            "Starter Plan: $24/mo - 5 projects, email support\n"
            "Pro Plan: $49/mo - Unlimited projects, AI insights included\n"
            "Enterprise Plan: $249/mo - SSO, SOC2, 99.99% SLA\n"
        )

        session.add_all(
            [
                Snapshot(
                    competitor_id=nova.id,
                    url="https://novacloud.example.com/pricing",
                    content_hash=content_hash(old_pricing),
                    raw_content=old_pricing,
                    page_title="Pricing — NovaCloud",
                    has_changes=False,
                    change_summary="Initial baseline snapshot captured.",
                    created_at=now - timedelta(days=3),
                ),
                Snapshot(
                    competitor_id=nova.id,
                    url="https://novacloud.example.com/pricing",
                    content_hash=content_hash(new_pricing),
                    raw_content=new_pricing,
                    page_title="Pricing — NovaCloud",
                    has_changes=True,
                    change_summary="Added Free Tier ($0/mo), raised Starter ($19 -> $24/mo) and Enterprise ($199 -> $249/mo).",
                    created_at=now - timedelta(hours=5),
                ),
                Snapshot(
                    competitor_id=pulse.id,
                    url="https://pulsemetrics.example.com/pricing",
                    content_hash=content_hash("Growth Plan: $79/mo\nScale Plan: $299/mo\n"),
                    raw_content="Growth Plan: $79/mo\nScale Plan: $299/mo\n",
                    page_title="PulseMetrics Pricing",
                    has_changes=False,
                    change_summary="Initial baseline snapshot captured.",
                    created_at=now - timedelta(hours=8),
                ),
            ]
        )

        session.add_all(
            [
                Alert(
                    competitor_id=nova.id,
                    alert_type=AlertType.PRICE_CHANGE,
                    priority=AlertPriority.CRITICAL,
                    title="NovaCloud introduced Free Tier & raised Starter/Enterprise pricing",
                    summary="Starter moved from $19/mo to $24/mo (+26%), Enterprise from $199/mo to $249/mo, and a new $0/mo Free Tier was added.",
                    source_url="https://novacloud.example.com/pricing",
                    is_read=False,
                    created_at=now - timedelta(hours=5),
                ),
                Alert(
                    competitor_id=nova.id,
                    alert_type=AlertType.NEW_FEATURE,
                    priority=AlertPriority.HIGH,
                    title="NovaCloud bundled AI insights into Pro Plan",
                    summary="Pro Plan remains $49/mo but now includes AI insights at no extra cost.",
                    source_url="https://novacloud.example.com/changelog",
                    is_read=False,
                    created_at=now - timedelta(hours=18),
                ),
                Alert(
                    competitor_id=pulse.id,
                    alert_type=AlertType.CONTENT_UPDATE,
                    priority=AlertPriority.MEDIUM,
                    title="PulseMetrics updated enterprise security section",
                    summary="Highlighted SOC2 Type II compliance and custom retention policies.",
                    source_url="https://pulsemetrics.example.com/features",
                    is_read=True,
                    created_at=now - timedelta(days=2),
                ),
            ]
        )

        session.add_all(
            [
                Analysis(
                    competitor_id=nova.id,
                    analysis_type=AnalysisType.PRICING_ANALYSIS,
                    title="Pricing Analysis — NovaCloud",
                    summary="Freemium pricing model with aggressive entry tier ($0) and mid-tier value expansion.",
                    result={
                        "pricing_model": "freemium",
                        "has_free_tier": True,
                        "has_enterprise_plan": True,
                        "plans": [
                            {"name": "Free Tier", "price": "$0/mo", "billing_cycle": "monthly", "features": ["2 projects", "Community support"]},
                            {"name": "Starter", "price": "$24/mo", "billing_cycle": "monthly", "features": ["5 projects", "Email support"]},
                            {"name": "Pro", "price": "$49/mo", "billing_cycle": "monthly", "features": ["Unlimited projects", "AI insights"]},
                            {"name": "Enterprise", "price": "$249/mo", "billing_cycle": "monthly", "features": ["SSO & SOC2", "99.99% SLA"]},
                        ],
                    },
                    model_used="demo_seed",
                    tokens_used=0,
                    created_at=now - timedelta(hours=4),
                ),
                Analysis(
                    competitor_id=nova.id,
                    analysis_type=AnalysisType.SWOT_ANALYSIS,
                    title="SWOT Analysis — NovaCloud",
                    summary="Strong bottom-up acquisition via new free tier, balanced by recent Starter/Enterprise price increases.",
                    result={
                        "strengths": ["New $0/mo free tier drives viral adoption", "AI insights bundled into Pro at $49/mo"],
                        "weaknesses": ["26% Starter price hike may frustrate small teams"],
                        "opportunities": ["Position flat predictable pricing against NovaCloud's raised tiers"],
                        "threats": ["Bundled AI features raise baseline market expectations"],
                    },
                    model_used="demo_seed",
                    tokens_used=0,
                    created_at=now - timedelta(hours=4),
                ),
            ]
        )

        await session.commit()
        print("Seeded demo data: NovaCloud & PulseMetrics with snapshots, alerts, and pricing/SWOT analyses.")


if __name__ == "__main__":
    asyncio.run(seed())
