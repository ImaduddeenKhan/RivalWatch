"""
RivalWatch — API Tests

Tests for the FastAPI endpoints.
"""

import pytest
from httpx import ASGITransport, AsyncClient

from app.main import app
from app.database import init_db


@pytest.fixture
async def client():
    """Create an async test client."""
    await init_db()
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as ac:
        yield ac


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
async def test_get_competitor(client):
    """Test getting a specific competitor."""
    # Create first
    payload = {
        "name": "Get Test",
        "website": "https://gettest.com",
    }
    create_resp = await client.post("/api/competitors", json=payload)
    competitor_id = create_resp.json()["id"]

    # Get it
    response = await client.get(f"/api/competitors/{competitor_id}")
    assert response.status_code == 200
    assert response.json()["name"] == "Get Test"


@pytest.mark.asyncio
async def test_get_competitor_not_found(client):
    """Test 404 for non-existent competitor."""
    response = await client.get("/api/competitors/99999")
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_competitor(client):
    """Test updating a competitor."""
    # Create
    payload = {"name": "Update Test", "website": "https://update.com"}
    create_resp = await client.post("/api/competitors", json=payload)
    competitor_id = create_resp.json()["id"]

    # Update
    update_payload = {"name": "Updated Name", "monitoring_frequency": "30"}
    response = await client.put(f"/api/competitors/{competitor_id}", json=update_payload)
    assert response.status_code == 200
    assert response.json()["name"] == "Updated Name"
    assert response.json()["monitoring_frequency"] == "30"


@pytest.mark.asyncio
async def test_delete_competitor(client):
    """Test deleting a competitor."""
    # Create
    payload = {"name": "Delete Test", "website": "https://delete.com"}
    create_resp = await client.post("/api/competitors", json=payload)
    competitor_id = create_resp.json()["id"]

    # Delete
    response = await client.delete(f"/api/competitors/{competitor_id}")
    assert response.status_code == 204

    # Verify gone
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
