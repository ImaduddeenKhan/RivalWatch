"""
RivalWatch — Change Detection Service

Detects and classifies changes between page snapshots.
Uses content hashing for structural changes and AI for semantic analysis.
"""

from __future__ import annotations

from typing import Any, Optional

from app.services.ai_engine import ai_engine
from app.utils.helpers import content_hash, get_logger

logger = get_logger(__name__)


class ChangeDetector:
    """
    Detects changes between two versions of a competitor's page.

    Uses a two-phase approach:
    1. Content hash comparison (fast, no AI cost)
    2. AI-powered semantic analysis (only when changes are detected)
    """

    async def detect_changes(
        self,
        old_content: Optional[str],
        new_content: str,
        competitor_name: str,
        url: str,
    ) -> dict[str, Any]:
        """
        Compare old and new content to detect meaningful changes.

        Args:
            old_content: Previous snapshot content (None if first scan)
            new_content: Current content
            competitor_name: Name of the competitor
            url: URL that was scraped

        Returns:
            Dict with change detection results
        """
        # First scan — no previous content to compare
        if old_content is None:
            logger.info(f"First scan for {competitor_name} ({url}) — no comparison needed")
            return {
                "has_changes": False,
                "is_first_scan": True,
                "change_type": "initial_scan",
                "summary": f"Initial scan captured for {competitor_name}",
            }

        # Phase 1: Quick hash comparison
        old_hash = content_hash(old_content)
        new_hash = content_hash(new_content)

        if old_hash == new_hash:
            logger.info(f"No changes detected for {competitor_name} ({url})")
            return {
                "has_changes": False,
                "is_first_scan": False,
                "change_type": "no_change",
                "summary": "No changes detected",
            }

        # Phase 2: AI-powered semantic analysis
        logger.info(f"Changes detected for {competitor_name} ({url}) — running AI analysis")
        try:
            analysis = await ai_engine.analyze_changes(
                old_content=old_content,
                new_content=new_content,
                competitor_name=competitor_name,
                url=url,
            )

            return {
                "has_changes": analysis.get("has_significant_changes", True),
                "is_first_scan": False,
                **analysis,
            }

        except Exception as e:
            logger.error(f"AI analysis failed, falling back to basic diff: {e}")
            return {
                "has_changes": True,
                "is_first_scan": False,
                "change_type": "content_update",
                "priority": "medium",
                "title": f"Content changes detected on {competitor_name}",
                "summary": f"Changes detected on {url} but AI analysis failed: {str(e)}",
                "ai_error": str(e),
            }

    def quick_diff_stats(self, old_content: str, new_content: str) -> dict[str, Any]:
        """
        Quick structural diff statistics (no AI).

        Returns word count changes, line changes, etc.
        """
        old_lines = old_content.splitlines()
        new_lines = new_content.splitlines()

        old_words = len(old_content.split())
        new_words = len(new_content.split())

        return {
            "old_lines": len(old_lines),
            "new_lines": len(new_lines),
            "line_diff": len(new_lines) - len(old_lines),
            "old_words": old_words,
            "new_words": new_words,
            "word_diff": new_words - old_words,
            "old_hash": content_hash(old_content),
            "new_hash": content_hash(new_content),
        }


# Singleton instance
change_detector = ChangeDetector()
