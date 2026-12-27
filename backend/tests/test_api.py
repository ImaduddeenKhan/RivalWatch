"""
RivalWatch — API Tests

Tests for the FastAPI endpoints.
"""

import pytest

from app.services.change_detector import change_detector
from app.utils.helpers import build_unified_diff, content_hash, validate_http_url


@pytest.mark.asyncio
async def test_health_check(client):
    """Test the health endpoint."""
    response = await client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "RivalWatch API"


@pytest.mark.asyncio
async def test_root(client):
    """Test the root endpoint."""
    response = await client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "RivalWatch"


@pytest.mark.asyncio
async def test_system_status(client):
    """Test system diagnostics endpoint exposes safe config status."""
    response = await client.get("/api/system/status")
    assert response.status_code == 200
    data = response.json()
    assert "ai" in data
    assert "notifications" in data
    assert "scheduler" in data
    assert "database" in data
    assert "api_key" not in str(data).lower()


@pytest.mark.asyncio
async def test_list_competitors_empty(client):
    """Test listing competitors when none exist."""
    response = await client.get("/api/competitors")
    assert response.status_code == 200
    data = response.json()
    assert data["total"] == 0
    assert data["items"] == []


@pytest.mark.asyncio
async def test_create_competitor(client):
    """Test creating a new competitor."""
    payload = {
        "name": "Test Competitor",
        "website": "https://example.com",
        "description": "A test competitor",
        "industry": "SaaS",
        "monitoring_urls": ["https://example.com/pricing"],
        "monitoring_frequency": "60",
    }
    response = await client.post("/api/competitors", json=payload)
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test Competitor"
    assert data["website"] == "https://example.com"
    assert data["status"] == "active"
    assert data["id"] is not None


@pytest.mark.asyncio
async def test_create_competitor_normalizes_and_blocks_ssrf(client):
    """URLs missing scheme get normalized; localhost/private IPs are rejected."""
    ok_resp = await client.post(
        "/api/competitors",
        json={"name": "Normalized", "website": "example.org"},
    )
    assert ok_resp.status_code == 201
    assert ok_resp.json()["website"] == "https://example.org"

    bad_resp = await client.post(
        "/api/competitors",
        json={"name": "Evil", "website": "http://127.0.0.1:8000/secret"},
    )
    assert bad_resp.status_code == 422


@pytest.mark.asyncio
async def test_get_competitor(client):
    """Test getting a specific competitor."""
    payload = {
        "name": "Get Test",
        "website": "https://gettest.com",
    }
    create_resp = await client.post("/api/competitors", json=payload)
    competitor_id = create_resp.json()["id"]

    response = await client.get(f"/api/competitors/{competitor_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Get Test"
    assert response.json()["total_alerts"] == 0
    assert response.json()["total_snapshots"] == 0


@pytest.mark.asyncio
async def test_competitor_report(client):
    """Test HTML report generation endpoint."""
    create_resp = await client.post(
        "/api/competitors",
        json={"name": "Report Co", "website": "https://report.example.com"},
    )
    competitor_id = create_resp.json()["id"]
    response = await client.get(f"/api/competitors/{competitor_id}/report")
    assert response.status_code == 200
    assert "Report Co" in response.text


@pytest.mark.asyncio
async def test_get_competitor_not_found(client):
    """Test 404 for non-existent competitor."""
    response = await client.get("/api/competitors/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_competitor(client):
    """Test updating a competitor."""
    payload = {"name": "Update Test", "website": "https://update.com"}
    create_resp = await client.post("/api/competitors", json=payload)
    competitor_id = create_resp.json()["id"]

    update_payload = {"name": "Updated Name", "monitoring_frequency": "30"}
    response = await client.put(f"/api/competitors/{competitor_id}", json=update_payload)
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"
    assert response.json()["monitoring_frequency"] == "30"


@pytest.mark.asyncio
async def test_delete_competitor(client):
    """Test deleting a competitor."""
    payload = {"name": "Delete Test", "website": "https://delete.com"}
    create_resp = await client.post("/api/competitors", json=payload)
    competitor_id = create_resp.json()["id"]

    response = await client.delete(f"/api/competitors/{competitor_id}")
    assert response.status_code == 204

    response = await client.get(f"/api/competitors/{competitor_id}")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_list_alerts_empty(client):
    """Test listing alerts when none exist."""
    response = await client.get("/api/alerts")
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.asyncio
async def test_alert_stats(client):
    """Test alert statistics endpoint."""
    response = await client.get("/api/alerts/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total" in data
    assert "unread" in data


@pytest.mark.asyncio
async def test_dashboard_overview(client):
    """Test dashboard overview stats."""
    response = await client.get("/api/analytics/overview")
    assert response.status_code == 200
    data = response.json()
    assert "total_competitors" in data
    assert "total_alerts" in data
    assert "snapshots_today" in data


def test_content_hash_normalizes_whitespace():
    """Whitespace-only formatting noise should not trigger false change alerts."""
    assert content_hash("Hello   world\n\n\nPlan $10") == content_hash("Hello world\nPlan $10")


def test_unified_diff_and_validate_url():
    """Unified diff captures changed pricing lines; SSRF check blocks private IPs."""
    diff = build_unified_diff("Starter Plan: $10/mo", "Starter Plan: $19/mo")
    assert "-Starter Plan: $10/mo" in diff
    assert "+Starter Plan: $19/mo" in diff

    assert validate_http_url("acme.com") == "https://acme.com"
    with pytest.raises(ValueError):
        validate_http_url("http://169.254.169.254/latest/meta-data/")
    with pytest.raises(ValueError):
        validate_http_url("http://localhost:3000")


@pytest.mark.asyncio
async def test_change_detector_heuristic_fallback(monkeypatch):
    """Without an AI key, change detector still produces useful pricing alerts."""
    monkeypatch.setattr("app.services.change_detector.ai_engine.is_configured", lambda: False)
    result = await change_detector.detect_changes(
        old_content="Pro plan is $29/mo",
        new_content="Pro plan is $49/mo",
        competitor_name="Acme",
        url="https://acme.com/pricing",
    )
    assert result["has_changes"] is True
    assert result["change_type"] == "price_change"
    assert result["priority"] == "high"
    assert "added" in result["summary"]


@pytest.mark.asyncio
async def test_pricing_swot_and_digest_endpoints(client, monkeypatch):
    """Pricing extraction, SWOT analysis, and digest endpoints work without an AI key."""
    from app import database
    from app.models.snapshot import Snapshot

    monkeypatch.setattr("app.api.competitors.ai_engine.is_configured", lambda: False)

    create_resp = await client.post(
        "/api/competitors",
        json={"name": "PriceCo", "website": "https://priceco.example.com"},
    )
    comp_id = create_resp.json()["id"]

    # Insert a snapshot directly using the isolated test DB session maker
    async with database.async_session_maker() as session:
        session.add(
            Snapshot(
                competitor_id=comp_id,
                url="https://priceco.example.com/pricing",
                content_hash=content_hash("Starter $19/mo\nPro $49/mo\nEnterprise $199/mo"),
                raw_content="Starter $19/mo\nPro $49/mo\nEnterprise $199/mo",
                page_title="Pricing",
                has_changes=False,
            )
        )
        await session.commit()

    pricing_resp = await client.post(f"/api/competitors/{comp_id}/analyze/pricing")
    assert pricing_resp.status_code == 200
    pricing_data = pricing_resp.json()
    assert pricing_data["analysis_type"] == "pricing_analysis"
    assert pricing_data["model_used"] == "heuristic_fallback"
    assert len(pricing_data["result"]["plans"]) == 3

    swot_resp = await client.post(f"/api/competitors/{comp_id}/analyze/swot")
    assert swot_resp.status_code == 200
    assert swot_resp.json()["analysis_type"] == "swot_analysis"

    list_resp = await client.get(f"/api/competitors/{comp_id}/analyses")
    assert list_resp.status_code == 200
    assert len(list_resp.json()) == 2

    digest_resp = await client.get("/api/analytics/digest?days=7")
    assert digest_resp.status_code == 200
    assert "summary_text" in digest_resp.json()
