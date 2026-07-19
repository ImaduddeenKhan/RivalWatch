"""
RivalWatch — Configuration

Loads environment variables from .env using Pydantic BaseSettings.
All settings are type-validated and documented.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

from pydantic_settings import BaseSettings, SettingsConfigDict


# Project root is two levels up from this file (backend/app/config.py → project root)
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent
BACKEND_ROOT = Path(__file__).resolve().parent.parent


class Settings(BaseSettings):
    """Application settings loaded from environment variables / .env file."""

    model_config = SettingsConfigDict(
        env_file=str(PROJECT_ROOT / ".env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ── AI Provider ──────────────────────────────────────────────
    ai_model: str = "gpt-5.5"
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    gemini_api_key: Optional[str] = None
    ollama_base_url: str = "http://localhost:11434"

    # ── Email Notifications ──────────────────────────────────────
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: Optional[str] = None
    smtp_password: Optional[str] = None
    smtp_from: Optional[str] = None
    alert_email_to: Optional[str] = None

    # ── Slack / Discord ──────────────────────────────────────────
    slack_webhook_url: Optional[str] = None
    discord_webhook_url: Optional[str] = None

    # ── Application ──────────────────────────────────────────────
    secret_key: str = "change-me-to-a-random-string-in-production"
    database_url: str = "sqlite+aiosqlite:///./data/rivalwatch.db"
    log_level: str = "INFO"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    dashboard_url: str = "http://localhost:3000"

    @property
    def email_configured(self) -> bool:
        """Check if email notifications are configured."""
        return all([self.smtp_user, self.smtp_password, self.smtp_from, self.alert_email_to])

    @property
    def slack_configured(self) -> bool:
        """Check if Slack notifications are configured."""
        return bool(self.slack_webhook_url)

    @property
    def discord_configured(self) -> bool:
        """Check if Discord notifications are configured."""
        return bool(self.discord_webhook_url)


# Singleton settings instance
settings = Settings()
