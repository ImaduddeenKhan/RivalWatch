"""
RivalWatch — Report Generator

Generates competitor comparison reports in HTML format.
"""

from __future__ import annotations

from datetime import datetime
from typing import Any

from jinja2 import Template

from app.utils.helpers import get_logger

logger = get_logger(__name__)

REPORT_TEMPLATE = """
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title }} — RivalWatch Report</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            padding: 40px;
            line-height: 1.6;
        }
        .container { max-width: 900px; margin: 0 auto; }
        h1 {
            font-size: 28px;
            background: linear-gradient(135deg, #3b82f6, #8b5cf6);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin-bottom: 8px;
        }
        .subtitle { color: #64748b; margin-bottom: 32px; }
        .competitor-card {
            background: #1e293b;
            border-radius: 12px;
            padding: 24px;
            margin-bottom: 24px;
            border: 1px solid #334155;
        }
        .competitor-card h2 { color: #f8fafc; margin-bottom: 12px; }
        .competitor-card .meta { color: #94a3b8; font-size: 14px; margin-bottom: 16px; }
        .badge {
            display: inline-block;
            padding: 2px 10px;
            border-radius: 9999px;
            font-size: 12px;
            font-weight: 600;
        }
        .badge-critical { background: #dc262622; color: #dc2626; }
        .badge-high { background: #f9731622; color: #f97316; }
        .badge-medium { background: #eab30822; color: #eab308; }
        .badge-low { background: #22c55e22; color: #22c55e; }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 16px;
        }
        th, td {
            text-align: left;
            padding: 10px 14px;
            border-bottom: 1px solid #334155;
        }
        th { color: #94a3b8; font-size: 13px; text-transform: uppercase; letter-spacing: 0.05em; }
        .footer {
            text-align: center;
            color: #64748b;
            font-size: 12px;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #334155;
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>{{ title }}</h1>
        <p class="subtitle">Generated on {{ generated_at }} by RivalWatch</p>

        {% for competitor in competitors %}
        <div class="competitor-card">
            <h2>{{ competitor.name }}</h2>
            <p class="meta">
                {{ competitor.website }}
                {% if competitor.industry %} · {{ competitor.industry }}{% endif %}
            </p>

            {% if competitor.recent_alerts %}
            <h3 style="margin-bottom: 12px; color: #94a3b8; font-size: 14px;">Recent Alerts</h3>
            <table>
                <tr>
                    <th>Priority</th>
                    <th>Type</th>
                    <th>Summary</th>
                    <th>Date</th>
                </tr>
                {% for alert in competitor.recent_alerts %}
                <tr>
                    <td><span class="badge badge-{{ alert.priority }}">{{ alert.priority | upper }}</span></td>
                    <td>{{ alert.alert_type | replace("_", " ") | title }}</td>
                    <td>{{ alert.summary }}</td>
                    <td>{{ alert.created_at }}</td>
                </tr>
                {% endfor %}
            </table>
            {% else %}
            <p style="color: #64748b;">No recent alerts</p>
            {% endif %}
        </div>
        {% endfor %}

        <div class="footer">
            <p>🔭 RivalWatch — Real-Time Competitor Intelligence Platform</p>
            <p>This is an automatically generated report.</p>
        </div>
    </div>
</body>
</html>
"""


class ReportGenerator:
    """Generates competitor analysis reports in HTML."""

    def generate_html(
        self,
        title: str,
        competitors: list[dict[str, Any]],
    ) -> str:
        """
        Generate an HTML competitor comparison report.

        Args:
            title: Report title
            competitors: List of competitor data dicts

        Returns:
            HTML string
        """
        template = Template(REPORT_TEMPLATE)
        html = str(
            template.render(
                title=title,
                competitors=competitors,
                generated_at=datetime.now().strftime("%B %d, %Y at %I:%M %p"),
            )
        )
        logger.info(f"Generated report: {title} ({len(competitors)} competitors)")
        return html


# Singleton instance
report_generator = ReportGenerator()
