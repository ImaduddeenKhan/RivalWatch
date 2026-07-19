"""
RivalWatch — Scheduler Service

APScheduler-based job scheduler for periodic competitor monitoring.
Uses SQLite job store for persistence across restarts.
"""

from __future__ import annotations

from datetime import datetime, timezone
from typing import Any, Optional

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config import settings
from app.database import async_session_maker
from app.models.alert import Alert, AlertPriority, AlertType
from app.models.competitor import Competitor, CompetitorStatus
from app.models.snapshot import Snapshot
from app.services.ai_engine import ai_engine
from app.services.change_detector import change_detector
from app.services.notifier import notifier_service
from app.services.scraper import scraper_service
from app.utils.helpers import content_hash, get_logger, utc_now

logger = get_logger(__name__)


class SchedulerService:
    """
    Manages scheduled competitor monitoring jobs.

    Each competitor gets its own APScheduler job with a configurable interval.
    Jobs persist across restarts via APScheduler's SQLite job store.
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler(
            timezone="UTC",
            job_defaults={
                "coalesce": True,  # Combine missed jobs
                "max_instances": 1,  # Don't overlap scans
                "misfire_grace_time": 300,  # 5 min grace for missed jobs
            },
        )

    async def start(self) -> None:
        """Start the scheduler and register jobs for all active competitors."""
        logger.info("Starting scheduler...")
        self.scheduler.start()

        # Load and register all active competitors
        async with async_session_maker() as session:
            stmt = select(Competitor).where(Competitor.status == CompetitorStatus.ACTIVE)
            result = await session.execute(stmt)
            competitors = result.scalars().all()

            for competitor in competitors:
                self._add_job(competitor)

            logger.info(f"Scheduler started with {len(competitors)} active jobs")

    def stop(self) -> None:
        """Gracefully shut down the scheduler."""
        logger.info("Stopping scheduler...")
        self.scheduler.shutdown(wait=True)

    def _add_job(self, competitor: Competitor) -> None:
        """Add or update a monitoring job for a competitor."""
        job_id = f"monitor_{competitor.id}"

        # Parse frequency (minutes)
        try:
            interval_minutes = int(competitor.monitoring_frequency)
        except ValueError:
            interval_minutes = 60  # Default to hourly

        # Remove existing job if any
        existing = self.scheduler.get_job(job_id)
        if existing:
            self.scheduler.remove_job(job_id)

        self.scheduler.add_job(
            self._scan_competitor,
            trigger=IntervalTrigger(minutes=interval_minutes),
            id=job_id,
            name=f"Monitor: {competitor.name}",
            args=[competitor.id],
            replace_existing=True,
        )

        logger.info(f"Scheduled monitoring for '{competitor.name}' every {interval_minutes}min")

    def add_competitor_job(self, competitor: Competitor) -> None:
        """Public method to add a monitoring job for a new competitor."""
        self._add_job(competitor)

    def remove_competitor_job(self, competitor_id: int) -> None:
        """Remove a monitoring job for a competitor."""
        job_id = f"monitor_{competitor_id}"
        existing = self.scheduler.get_job(job_id)
        if existing:
            self.scheduler.remove_job(job_id)
            logger.info(f"Removed monitoring job for competitor {competitor_id}")

    def update_competitor_job(self, competitor: Competitor) -> None:
        """Update monitoring frequency for a competitor."""
        self._add_job(competitor)

    async def trigger_scan(self, competitor_id: int) -> dict[str, Any]:
        """Manually trigger an immediate scan for a competitor."""
        logger.info(f"Manual scan triggered for competitor {competitor_id}")
        return await self._scan_competitor(competitor_id)

    async def _scan_competitor(self, competitor_id: int) -> dict[str, Any]:
        """
        Core scanning logic: scrape → detect changes → analyze → alert.

        This is called by the scheduler on each interval.
        """
        results: dict[str, Any] = {"competitor_id": competitor_id, "scanned_urls": []}

        async with async_session_maker() as session:
            try:
                # Get competitor
                competitor = await session.get(Competitor, competitor_id)
                if not competitor:
                    logger.error(f"Competitor {competitor_id} not found")
                    return {"error": "Competitor not found"}

                if competitor.status != CompetitorStatus.ACTIVE:
                    logger.info(f"Skipping paused competitor: {competitor.name}")
                    return {"skipped": True, "reason": "Competitor is paused"}

                # Determine URLs to scrape
                urls = competitor.monitoring_urls or []
                if not urls and competitor.website:
                    urls = [competitor.website]

                if not urls:
                    logger.warning(f"No URLs configured for {competitor.name}")
                    return {"error": "No URLs to monitor"}

                logger.info(f"Scanning {competitor.name}: {len(urls)} URLs")

                # Scrape all URLs
                scraped_pages = await scraper_service.scrape_multiple(urls)

                for page in scraped_pages:
                    if not page.success:
                        results["scanned_urls"].append({
                            "url": page.url,
                            "success": False,
                            "error": page.error,
                        })
                        continue

                    # Get previous snapshot for this URL
                    stmt = (
                        select(Snapshot)
                        .where(
                            Snapshot.competitor_id == competitor_id,
                            Snapshot.url == page.url,
                        )
                        .order_by(Snapshot.created_at.desc())
                        .limit(1)
                    )
                    result = await session.execute(stmt)
                    previous_snapshot = result.scalar_one_or_none()

                    # Detect changes
                    old_content = previous_snapshot.raw_content if previous_snapshot else None
                    changes = await change_detector.detect_changes(
                        old_content=old_content,
                        new_content=page.markdown_content,
                        competitor_name=competitor.name,
                        url=page.url,
                    )

                    # Save new snapshot
                    new_snapshot = Snapshot(
                        competitor_id=competitor_id,
                        url=page.url,
                        content_hash=page.content_hash,
                        raw_content=page.markdown_content,
                        extracted_data=page.extracted_data,
                        page_title=page.title,
                        has_changes=changes.get("has_changes", False),
                        change_summary=changes.get("summary", ""),
                    )
                    session.add(new_snapshot)

                    # Create alert if significant changes detected
                    if changes.get("has_changes") and not changes.get("is_first_scan"):
                        alert_type_str = changes.get("change_type", "general")
                        try:
                            alert_type = AlertType(alert_type_str)
                        except ValueError:
                            alert_type = AlertType.GENERAL

                        priority_str = changes.get("priority", "medium")
                        try:
                            alert_priority = AlertPriority(priority_str)
                        except ValueError:
                            alert_priority = AlertPriority.MEDIUM

                        alert = Alert(
                            competitor_id=competitor_id,
                            alert_type=alert_type,
                            priority=alert_priority,
                            title=changes.get("title", f"Changes detected on {competitor.name}"),
                            summary=changes.get("summary", "Content changes detected"),
                            details=changes.get("details"),
                            source_url=page.url,
                        )
                        session.add(alert)

                        # Send notifications
                        try:
                            notify_results = await notifier_service.send_alert(
                                title=alert.title,
                                summary=alert.summary,
                                competitor_name=competitor.name,
                                priority=priority_str,
                                alert_type=alert_type_str,
                                source_url=page.url,
                            )
                            alert.is_notified = any(notify_results.values())
                        except Exception as e:
                            logger.error(f"Notification failed: {e}")

                    results["scanned_urls"].append({
                        "url": page.url,
                        "success": True,
                        "has_changes": changes.get("has_changes", False),
                        "change_type": changes.get("change_type", ""),
                    })

                # Update competitor last_scanned_at
                competitor.last_scanned_at = utc_now()
                await session.commit()

                logger.info(
                    f"Scan complete for {competitor.name}: "
                    f"{sum(1 for u in results['scanned_urls'] if u.get('success'))}/{len(urls)} successful"
                )

            except Exception as e:
                logger.exception(f"Scan failed for competitor {competitor_id}: {e}")
                await session.rollback()

                # Update competitor status to error
                try:
                    competitor = await session.get(Competitor, competitor_id)
                    if competitor:
                        competitor.status = CompetitorStatus.ERROR
                        await session.commit()
                except Exception:
                    pass

                results["error"] = str(e)

        return results

    def get_job_info(self) -> list[dict[str, Any]]:
        """Get info about all scheduled jobs."""
        jobs = []
        for job in self.scheduler.get_jobs():
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run": str(job.next_run_time) if job.next_run_time else None,
                "trigger": str(job.trigger),
            })
        return jobs


# Singleton instance
scheduler_service = SchedulerService()
