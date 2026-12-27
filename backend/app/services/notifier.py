"""
RivalWatch — Notification Service

Sends alerts via Email (SMTP), Slack webhooks, and Discord webhooks.
"""

from __future__ import annotations

import html
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Any

import aiohttp
import aiosmtplib

from app.config import settings
from app.utils.helpers import get_logger, truncate

logger = get_logger(__name__)

# Priority colors for Slack/Discord
PRIORITY_COLORS = {
    "critical": "#dc2626",  # Red
    "high": "#f97316",  # Orange
    "medium": "#eab308",  # Yellow
    "low": "#22c55e",  # Green
}

PRIORITY_EMOJIS = {
    "critical": "🔴",
    "high": "🟠",
    "medium": "🟡",
    "low": "🟢",
}


class NotifierService:
    """Multi-channel notification service."""

    async def send_alert(
        self,
        title: str,
        summary: str,
        competitor_name: str,
        priority: str = "medium",
        alert_type: str = "general",
        source_url: str = "",
        details: dict[str, Any] | None = None,
        channel: str | None = None,
    ) -> dict[str, bool]:
        """
        Send an alert to configured channels (or a single specified channel).

        Returns dict of channel: success status.
        """
        results: dict[str, bool] = {}

        if (channel in (None, "email")) and settings.email_configured:
            results["email"] = await self._send_email(
                title=title,
                summary=summary,
                competitor_name=competitor_name,
                priority=priority,
                alert_type=alert_type,
                source_url=source_url,
            )

        if (channel in (None, "slack")) and settings.slack_configured:
            results["slack"] = await self._send_slack(
                title=title,
                summary=summary,
                competitor_name=competitor_name,
                priority=priority,
                alert_type=alert_type,
                source_url=source_url,
            )

        if (channel in (None, "discord")) and settings.discord_configured:
            results["discord"] = await self._send_discord(
                title=title,
                summary=summary,
                competitor_name=competitor_name,
                priority=priority,
                alert_type=alert_type,
                source_url=source_url,
            )

        if not results:
            logger.warning("No matching notification channels configured — alert not sent")

        return results

    async def _send_email(
        self,
        title: str,
        summary: str,
        competitor_name: str,
        priority: str,
        alert_type: str,
        source_url: str,
    ) -> bool:
        """Send alert via SMTP email."""
        try:
            emoji = PRIORITY_EMOJIS.get(priority, "🔔")
            safe_title = html.escape(title)
            safe_summary = html.escape(summary)
            safe_competitor = html.escape(competitor_name)
            safe_type = html.escape(alert_type.replace("_", " ").title())
            safe_priority = html.escape(priority.upper())
            safe_url = html.escape(source_url, quote=True) if source_url else ""
            accent = PRIORITY_COLORS.get(priority, "#3b82f6")

            msg = MIMEMultipart("alternative")
            msg["Subject"] = f"{emoji} RivalWatch Alert: {truncate(title, 120)}"
            msg["From"] = settings.smtp_from or ""
            msg["To"] = settings.alert_email_to or ""

            text_body = f"""
RivalWatch Alert
================

Competitor: {competitor_name}
Priority: {priority.upper()}
Type: {alert_type.replace("_", " ").title()}

{title}

{summary}

{f"Source: {source_url}" if source_url else ""}

---
Sent by RivalWatch — Real-Time Competitor Intelligence
"""

            source_link = (
                f'<a href="{safe_url}" style="color: #3b82f6; text-decoration: none;">'
                "View Source →</a>"
                if safe_url
                else ""
            )

            html_body = f"""
<html>
<body style="font-family: Inter, Arial, sans-serif; background: #0f172a; color: #e2e8f0; padding: 20px;">
  <div style="max-width: 600px; margin: 0 auto; background: #1e293b; border-radius: 12px; padding: 24px; border-left: 4px solid {accent};">
    <h2 style="margin: 0 0 8px 0; color: #f8fafc;">{emoji} {safe_title}</h2>
    <p style="margin: 0 0 16px 0; color: #94a3b8; font-size: 14px;">
      <strong>{safe_competitor}</strong> &middot;
      <span style="color: {accent}">{safe_priority}</span> &middot;
      {safe_type}
    </p>
    <p style="margin: 0 0 16px 0; line-height: 1.6;">{safe_summary}</p>
    {source_link}
    <hr style="border: none; border-top: 1px solid #334155; margin: 20px 0;">
    <p style="color: #64748b; font-size: 12px; margin: 0;">Sent by RivalWatch — Real-Time Competitor Intelligence</p>
  </div>
</body>
</html>
"""

            msg.attach(MIMEText(text_body, "plain"))
            msg.attach(MIMEText(html_body, "html"))

            await aiosmtplib.send(
                msg,
                hostname=settings.smtp_host,
                port=settings.smtp_port,
                username=settings.smtp_user,
                password=settings.smtp_password,
                start_tls=True,
            )

            logger.info(f"Email alert sent: {title}")
            return True

        except Exception as e:
            logger.error(f"Failed to send email alert: {e}")
            return False

    async def _send_slack(
        self,
        title: str,
        summary: str,
        competitor_name: str,
        priority: str,
        alert_type: str,
        source_url: str,
    ) -> bool:
        """Send alert via Slack webhook."""
        if not settings.slack_webhook_url:
            return False
        try:
            emoji = PRIORITY_EMOJIS.get(priority, "🔔")
            color = PRIORITY_COLORS.get(priority, "#3b82f6")

            blocks: list[dict[str, Any]] = [
                {
                    "type": "header",
                    "text": {
                        "type": "plain_text",
                        "text": truncate(f"{emoji} {title}", 150),
                    },
                },
                {
                    "type": "section",
                    "fields": [
                        {
                            "type": "mrkdwn",
                            "text": f"*Competitor:*\n{competitor_name}",
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Priority:*\n{priority.upper()}",
                        },
                        {
                            "type": "mrkdwn",
                            "text": f"*Type:*\n{alert_type.replace('_', ' ').title()}",
                        },
                    ],
                },
                {
                    "type": "section",
                    "text": {
                        "type": "mrkdwn",
                        "text": truncate(summary, 2800),
                    },
                },
            ]

            if source_url:
                blocks.append({
                    "type": "actions",
                    "elements": [
                        {
                            "type": "button",
                            "text": {"type": "plain_text", "text": "View Source"},
                            "url": source_url,
                        }
                    ],
                })

            payload = {"attachments": [{"color": color, "blocks": blocks}]}

            async with (
                aiohttp.ClientSession() as session,
                session.post(
                    settings.slack_webhook_url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp,
            ):
                if resp.status == 200:
                    logger.info(f"Slack alert sent: {title}")
                    return True
                logger.error(f"Slack webhook returned {resp.status}")
                return False

        except Exception as e:
            logger.error(f"Failed to send Slack alert: {e}")
            return False

    async def _send_discord(
        self,
        title: str,
        summary: str,
        competitor_name: str,
        priority: str,
        alert_type: str,
        source_url: str,
    ) -> bool:
        """Send alert via Discord webhook."""
        if not settings.discord_webhook_url:
            return False
        try:
            emoji = PRIORITY_EMOJIS.get(priority, "🔔")
            color = int(PRIORITY_COLORS.get(priority, "#3b82f6").lstrip("#"), 16)

            embed: dict[str, Any] = {
                "title": truncate(f"{emoji} {title}", 256),
                "description": truncate(summary, 4000),
                "color": color,
                "fields": [
                    {
                        "name": "Competitor",
                        "value": truncate(competitor_name, 1024),
                        "inline": True,
                    },
                    {
                        "name": "Priority",
                        "value": priority.upper(),
                        "inline": True,
                    },
                    {
                        "name": "Type",
                        "value": alert_type.replace("_", " ").title(),
                        "inline": True,
                    },
                ],
                "footer": {
                    "text": "RivalWatch — Real-Time Competitor Intelligence",
                },
            }

            if source_url:
                embed["url"] = source_url

            payload = {"embeds": [embed]}

            async with (
                aiohttp.ClientSession() as session,
                session.post(
                    settings.discord_webhook_url,
                    json=payload,
                    timeout=aiohttp.ClientTimeout(total=10),
                ) as resp,
            ):
                if resp.status in (200, 204):
                    logger.info(f"Discord alert sent: {title}")
                    return True
                logger.error(f"Discord webhook returned {resp.status}")
                return False

        except Exception as e:
            logger.error(f"Failed to send Discord alert: {e}")
            return False


# Singleton instance
notifier_service = NotifierService()
