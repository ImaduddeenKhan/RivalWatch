"""
RivalWatch — Change Detection Service

Detects and classifies changes between page snapshots.
Uses content hashing for structural changes and AI for semantic analysis.
"""

from __future__ import annotations

import re
from typing import Any

from app.services.ai_engine import ai_engine
from app.utils.helpers import (
    build_unified_diff,
    content_hash,
    get_logger,
    normalize_content,
    truncate,
)

logger = get_logger(__name__)

_PRICE_PATTERN = re.compile(r"(\$|€|£|₹|USD|EUR|GBP|INR|pricing|price|per month|/mo|/yr|annual|discount|sale|offer)", re.IGNORECASE)
_PRODUCT_PATTERN = re.compile(r"\b(launch|launched|new feature|introducing|now available|release|beta|changelog)\b", re.IGNORECASE)


class ChangeDetector:
    """
    Detects changes between two versions of a competitor's page.

    Uses a two-phase approach:
    1. Normalized content hash comparison (fast, no AI cost)
    2. AI-powered semantic analysis when configured, or clean heuristic diff fallback
       so monitoring works even without an API key.
    """

    def _heuristic_analysis(
        self,
        old_content: str,
        new_content: str,
        competitor_name: str,
        url: str,
        ai_error: str | None = None,
    ) -> dict[str, Any]:
        diff_text = build_unified_diff(old_content, new_content, max_chars=2500)
        added_lines = [
            line[1:].strip()
            for line in diff_text.splitlines()
            if line.startswith("+") and not line.startswith("+++") and line[1:].strip()
        ]
        removed_lines = [
            line[1:].strip()
            for line in diff_text.splitlines()
            if line.startswith("-") and not line.startswith("---") and line[1:].strip()
        ]

        changed_sample = " ".join(added_lines + removed_lines)
        if _PRICE_PATTERN.search(changed_sample):
            change_type = "price_change"
            priority = "high"
            title = f"Possible pricing update on {competitor_name}"
        elif _PRODUCT_PATTERN.search(changed_sample):
            change_type = "new_feature"
            priority = "medium"
            title = f"New product/feature update on {competitor_name}"
        else:
            change_type = "content_update"
            priority = "medium" if (len(added_lines) + len(removed_lines)) >= 5 else "low"
            title = f"Content changed on {competitor_name}"

        summary = (
            f"Detected {len(added_lines)} added and {len(removed_lines)} removed line(s) on {url}."
        )
        if added_lines:
            summary += f" Sample addition: {truncate(added_lines[0], 180)}"
        if ai_error:
            summary += " (AI summary unavailable; showing diff summary.)"

        details: dict[str, Any] = {
            "mode": "diff_fallback",
            "added_count": len(added_lines),
            "removed_count": len(removed_lines),
            "added_preview": added_lines[:5],
            "removed_preview": removed_lines[:5],
        }
        if ai_error:
            details["ai_error"] = ai_error

        return {
            "has_changes": bool(added_lines or removed_lines),
            "is_first_scan": False,
            "change_type": change_type,
            "priority": priority,
            "title": title,
            "summary": summary,
            "details": details,
        }

    async def detect_changes(
        self,
        old_content: str | None,
        new_content: str,
        competitor_name: str,
        url: str,
    ) -> dict[str, Any]:
        """Compare old and new content to detect meaningful changes."""
        if old_content is None:
            logger.info(f"First scan for {competitor_name} ({url}) — no comparison needed")
            return {
                "has_changes": False,
                "is_first_scan": True,
                "change_type": "initial_scan",
                "summary": f"Initial scan captured for {competitor_name}",
            }

        # Phase 1: Normalized content hash comparison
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

        # Phase 2: AI analysis when configured, otherwise useful non-AI diff fallback
        if not ai_engine.is_configured():
            logger.info(
                f"Changes detected for {competitor_name} ({url}) — using non-AI diff analysis"
            )
            return self._heuristic_analysis(old_content, new_content, competitor_name, url)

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
            return self._heuristic_analysis(
                old_content, new_content, competitor_name, url, ai_error=str(e)
            )

    def quick_diff_stats(self, old_content: str, new_content: str) -> dict[str, Any]:
        """Quick structural diff statistics (no AI)."""
        norm_old = normalize_content(old_content)
        norm_new = normalize_content(new_content)
        old_lines = norm_old.splitlines()
        new_lines = norm_new.splitlines()

        old_words = len(norm_old.split())
        new_words = len(norm_new.split())

        return {
            "old_lines": len(old_lines),
            "new_lines": len(new_lines),
            "line_diff": len(new_lines) - len(old_lines),
            "old_words": old_words,
            "new_words": new_words,
            "word_diff": new_words - old_words,
            "old_hash": content_hash(old_content),
            "new_hash": content_hash(new_content),
            "unified_diff": build_unified_diff(old_content, new_content, max_chars=8000),
        }


# Singleton instance
change_detector = ChangeDetector()
