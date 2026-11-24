"""Tests for FastAPI Web Radar Dashboard."""

from fastapi.testclient import TestClient
from src.ui.app import app

client = TestClient(app)


def test_dashboard_html_render():
    response = client.get("/")
    assert response.status_code == 200
    assert "Remote AI Contract Radar" in response.text
    assert "Alaa Eddine Roucadi" in response.text


def test_api_leads_endpoint():
    response = client.get("/api/leads")
    assert response.status_code == 200
    data = response.json()
    assert "leads" in data
    assert "count" in data


def test_api_stats_endpoint():
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_active_contracts" in data
    assert "high_yield_contracts" in data
    assert "tier_a_opportunities" in data
