"""
RivalWatch — Configuration

Loads environment variables from .env using Pydantic BaseSettings.
All settings are type-validated and documented.
"""

from __future__ import annotations

from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

# Project root is two levels up from this file (backend/app/config.py -> project root)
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
    ai_model: str = "gpt-4o-mini"
    openai_api_key: str | None = None
    anthropic_api_key: str | None = None
    gemini_api_key: str | None = None
    ollama_base_url: str = "http://localhost:11434"
    enable_ollama: bool = False

    # ── Email Notifications ──────────────────────────────────────
    smtp_host: str = "smtp.gmail.com"
    smtp_port: int = 587
    smtp_user: str | None = None
    smtp_password: str | None = None
    smtp_from: str | None = None
    alert_email_to: str | None = None

    # ── Slack / Discord ──────────────────────────────────────────
    slack_webhook_url: str | None = None
    discord_webhook_url: str | None = None

    # ── Application ──────────────────────────────────────────────
    secret_key: str = "change-me-to-a-random-string-in-production"
    database_url: str = "sqlite+aiosqlite:///./data/rivalwatch.db"
    log_level: str = "INFO"
    backend_host: str = "0.0.0.0"
    backend_port: int = 8000
    dashboard_url: str = "http://localhost:3000"
    auto_scan_on_create: bool = True

    @property
    def resolved_database_url(self) -> str:
        """Resolve relative SQLite paths against BACKEND_ROOT so CWD never splits DBs."""
        url = self.database_url
        if url.startswith("sqlite") and ":///" in url and ":memory:" not in url:
            prefix, raw_path = url.split(":///", 1)
            path = Path(raw_path)
            if not path.is_absolute():
                resolved = (BACKEND_ROOT / path).resolve()
                return f"{prefix}:///{resolved.as_posix()}"
        return url

    @property
    def ai_provider(self) -> str:
        """Infer active AI provider from configured model name."""
        model = (self.ai_model or "").lower()
        if model.startswith("ollama/"):
            return "ollama"
        if model.startswith("gemini/") or "gemini" in model:
            return "gemini"
        if model.startswith("anthropic/") or model.startswith("claude"):
            return "anthropic"
        return "openai"

    @property
    def active_ai_api_key(self) -> str | None:
        """Return the API key matching the currently configured AI model."""
        provider = self.ai_provider
        if provider == "openai":
            return self.openai_api_key or None
        if provider == "anthropic":
            return self.anthropic_api_key or None
        if provider == "gemini":
            return self.gemini_api_key or None
        return None

    @property
    def ai_configured(self) -> bool:
        """Check whether the currently selected AI provider has credentials."""
        provider = self.ai_provider
        if provider == "ollama":
            return bool(self.ollama_base_url)
        return bool(self.active_ai_api_key)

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
