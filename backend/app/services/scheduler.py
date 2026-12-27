"""
RivalWatch — Scheduler Service

APScheduler-based job scheduler for periodic competitor monitoring.
Jobs are automatically reconstructed from active competitors in SQLite on startup.
"""

from __future__ import annotations

import asyncio
from typing import Any

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.interval import IntervalTrigger
from sqlalchemy import select

from app.database import async_session_maker
from app.models.alert import Alert, AlertPriority, AlertType
from app.models.competitor import Competitor, CompetitorStatus
from app.models.snapshot import Snapshot
from app.services.change_detector import change_detector
from app.services.notifier import notifier_service
from app.services.scraper import scraper_service
from app.utils.helpers import get_logger, utc_now

logger = get_logger(__name__)


class SchedulerService:
    """
    Manages scheduled competitor monitoring jobs.

    Each active competitor gets its own APScheduler interval job, rebuilt
    from the database whenever the backend starts.
    """

    def __init__(self):
        self.scheduler = AsyncIOScheduler(
            timezone="UTC",
            job_defaults={
                "coalesce": True,
                "max_instances": 1,
                "misfire_grace_time": 300,
            },
        )
        self._running_scans: set[int] = set()
        self._last_scan_results: dict[int, dict[str, Any]] = {}
        self._bg_tasks: set[asyncio.Task[Any]] = set()

    async def start(self) -> None:
        """Start the scheduler and register jobs for all active competitors."""
        if not self.scheduler.running:
            logger.info("Starting scheduler...")
            self.scheduler.start()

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
        if self.scheduler.running:
            self.scheduler.shutdown(wait=False)

    def _add_job(self, competitor: Competitor) -> None:
        """Add or update a monitoring job for a competitor."""
        job_id = f"monitor_{competitor.id}"

        try:
            interval_minutes = max(5, int(competitor.monitoring_frequency))
        except (TypeError, ValueError):
            interval_minutes = 60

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

    def is_scanning(self, competitor_id: int) -> bool:
        return competitor_id in self._running_scans

    def get_last_scan_result(self, competitor_id: int) -> dict[str, Any] | None:
        return self._last_scan_results.get(competitor_id)

    def get_running_scans(self) -> list[int]:
        return sorted(self._running_scans)

    def trigger_scan_background(self, competitor_id: int) -> bool:
        """Schedule an immediate non-blocking scan; returns False if already running."""
        if competitor_id in self._running_scans:
            return False

        task = asyncio.create_task(self._scan_competitor(competitor_id))
        self._bg_tasks.add(task)
        task.add_done_callback(self._bg_tasks.discard)
        return True

    async def trigger_scan(self, competitor_id: int) -> dict[str, Any]:
        """Trigger an immediate scan and wait for completion."""
        logger.info(f"Manual scan triggered for competitor {competitor_id}")
        return await self._scan_competitor(competitor_id)

    async def _scan_competitor(self, competitor_id: int) -> dict[str, Any]:
        """Core scanning logic: scrape -> detect changes -> analyze -> alert."""
        if competitor_id in self._running_scans:
            return {"competitor_id": competitor_id, "skipped": True, "reason": "Scan already in progress"}

        self._running_scans.add(competitor_id)
        results: dict[str, Any] = {
            "competitor_id": competitor_id,
            "scanned_urls": [],
            "started_at": utc_now().isoformat(),
        }

        async with async_session_maker() as session:
            try:
                competitor = await session.get(Competitor, competitor_id)
                if not competitor:
                    logger.error(f"Competitor {competitor_id} not found")
                    results["error"] = "Competitor not found"
                    return results

                if competitor.status == CompetitorStatus.PAUSED:
                    logger.info(f"Skipping paused competitor: {competitor.name}")
                    results["skipped"] = True
                    results["reason"] = "Competitor is paused"
                    return results

                raw_urls = list(competitor.monitoring_urls or [])
                if not raw_urls and competitor.website:
                    raw_urls = [competitor.website]

                if not raw_urls:
                    logger.warning(f"No URLs configured for {competitor.name}")
                    results["error"] = "No URLs to monitor"
                    return results

                logger.info(f"Scanning {competitor.name}: {len(raw_urls)} URL(s)")

                scraped_pages = await scraper_service.scrape_multiple(raw_urls)
                success_count = 0

                for page in scraped_pages:
                    if not page.success:
                        results["scanned_urls"].append({
                            "url": page.url,
                            "success": False,
                            "error": page.error,
                        })
                        continue

                    success_count += 1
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

                    old_content = previous_snapshot.raw_content if previous_snapshot else None
                    changes = await change_detector.detect_changes(
                        old_content=old_content,
                        new_content=page.markdown_content,
                        competitor_name=competitor.name,
                        url=page.url,
                    )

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
                        except Exception as exc:
                            logger.error(f"Notification failed: {exc}")

                    results["scanned_urls"].append({
                        "url": page.url,
                        "success": True,
                        "has_changes": changes.get("has_changes", False),
                        "change_type": changes.get("change_type", ""),
                    })

                competitor.last_scanned_at = utc_now()
                if success_count > 0 and competitor.status == CompetitorStatus.ERROR:
                    competitor.status = CompetitorStatus.ACTIVE
                await session.commit()

                logger.info(
                    f"Scan complete for {competitor.name}: {success_count}/{len(raw_urls)} successful"
                )

            except Exception as exc:
                logger.exception(f"Scan failed for competitor {competitor_id}: {exc}")
                await session.rollback()
                results["error"] = str(exc)
            finally:
                results["finished_at"] = utc_now().isoformat()
                self._last_scan_results[competitor_id] = results
                self._running_scans.discard(competitor_id)

        return results

    def get_job_info(self) -> list[dict[str, Any]]:
        """Get info about all scheduled jobs safely even before scheduler starts."""
        jobs = []
        for job in self.scheduler.get_jobs():
            next_run_time = getattr(job, "next_run_time", None)
            jobs.append({
                "id": job.id,
                "name": job.name,
                "next_run": str(next_run_time) if next_run_time else None,
                "trigger": str(job.trigger),
            })
        return jobs


# Singleton instance
scheduler_service = SchedulerService()
