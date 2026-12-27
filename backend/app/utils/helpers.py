"""
RivalWatch — Utility Helpers

Common utility functions used across the application.
"""

from __future__ import annotations

import difflib
import hashlib
import ipaddress
import logging
import re
from datetime import UTC, datetime
from urllib.parse import urlparse

from app.config import settings

_BLOCKED_HOSTS = {"localhost", "localhost.localdomain", "0.0.0.0"}


def get_logger(name: str) -> logging.Logger:
    """Get a configured logger instance."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )
        handler.setFormatter(formatter)
        logger.addHandler(handler)
    logger.setLevel(settings.log_level.upper())
    return logger


def normalize_content(content: str) -> str:
    """Normalize scraped markdown to reduce noisy hash diffs."""
    lines = []
    for raw_line in content.splitlines():
        line = re.sub(r"[ \t]+", " ", raw_line).strip()
        if line:
            lines.append(line)
    return "\n".join(lines)


def content_hash(content: str) -> str:
    """Generate a SHA-256 hash of normalized content for change detection."""
    normalized = normalize_content(content)
    return hashlib.sha256(normalized.encode("utf-8")).hexdigest()


def build_unified_diff(
    old_content: str,
    new_content: str,
    max_chars: int = 8000,
    context_lines: int = 2,
) -> str:
    """Create a compact unified diff between two normalized page snapshots."""
    old_lines = normalize_content(old_content).splitlines()
    new_lines = normalize_content(new_content).splitlines()
    diff_lines = list(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile="previous",
            tofile="current",
            n=context_lines,
            lineterm="",
        )
    )
    diff_text = "\n".join(diff_lines)
    return truncate(diff_text, max_chars) if diff_text else ""


def validate_http_url(url: str, *, allow_empty: bool = False) -> str:
    """Validate and normalize an HTTP(S) URL while blocking local/private SSRF targets."""
    cleaned = url.strip()
    if not cleaned:
        if allow_empty:
            return cleaned
        raise ValueError("URL cannot be empty")

    if "://" not in cleaned:
        cleaned = f"https://{cleaned}"

    parsed = urlparse(cleaned)
    if parsed.scheme not in {"http", "https"}:
        raise ValueError("Only http:// and https:// URLs are supported")

    hostname = (parsed.hostname or "").lower().rstrip(".")
    if not hostname:
        raise ValueError("URL must include a valid hostname")

    if hostname in _BLOCKED_HOSTS or hostname.endswith(".local"):
        raise ValueError("Local/internal hostnames are not allowed")

    try:
        ip = ipaddress.ip_address(hostname)
    except ValueError:
        ip = None

    if ip is not None and (
        ip.is_private
        or ip.is_loopback
        or ip.is_link_local
        or ip.is_reserved
        or ip.is_multicast
        or ip.is_unspecified
    ):
        raise ValueError("Private or internal IP addresses are not allowed")

    return cleaned


def utc_now() -> datetime:
    """Get current UTC datetime."""
    return datetime.now(UTC)


def truncate(text: str, max_length: int = 500) -> str:
    """Truncate text to max_length with ellipsis."""
    if len(text) <= max_length:
        return text
    return text[: max_length - 3] + "..."
