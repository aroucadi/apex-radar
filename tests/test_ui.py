"""Tests for FastAPI Web Radar Dashboard and Strike Studio."""

from fastapi.testclient import TestClient
from src.ui.app import app
from src.storage.database import Database

client = TestClient(app)


def test_dashboard_html_render():
    response = client.get("/")
    assert response.status_code == 200
    assert "Remote AI Contract Radar" in response.text
    assert "Alaa Eddine Roucadi" in response.text
    assert "Apex Terminal" in response.text
    # Verify in-situ drawers and strategic narrative lenses
    assert "simulator-drawer" in response.text
    assert "calibration-drawer" in response.text
    assert "lens-chip-mcp_sdlc" in response.text
    assert "lens-chip-alignify_flow" in response.text
    assert "lens-chip-safe_banking" in response.text
    assert "shortcuts-modal" in response.text
    # Verify anti-generic features: ambient corridor pulse, mobile thumb dock, and sandbox
    assert "REGIONAL YIELD CORRIDORS" in response.text
    assert "sandbox-input" in response.text
    assert "Mobile Quick Actions" in response.text


def test_simulator_page_render():
    response = client.get("/simulator")
    assert response.status_code == 200
    assert "B2B Rate Simulator" in response.text
    assert "Alaa Eddine Roucadi" in response.text


def test_calibration_page_render():
    response = client.get("/calibration")
    assert response.status_code == 200
    assert "Radar Calibration" in response.text
    assert "Alaa Eddine Roucadi" in response.text


def test_api_leads_endpoint():
    response = client.get("/api/leads")
    assert response.status_code == 200
    data = response.json()
    assert "leads" in data
    assert "count" in data
    if data["leads"]:
        lead = data["leads"][0]
        assert "pitch_pack" in lead
        assert "inmail_hook" in lead["pitch_pack"]
        assert "lenses" in lead["pitch_pack"]
        assert "mcp_sdlc" in lead["pitch_pack"]["lenses"]
        assert "alignify_flow" in lead["pitch_pack"]["lenses"]
        assert "safe_banking" in lead["pitch_pack"]["lenses"]


def test_api_stats_endpoint():
    response = client.get("/api/stats")
    assert response.status_code == 200
    data = response.json()
    assert "total_active_contracts" in data
    assert "high_yield_contracts" in data
    assert "tier_a_opportunities" in data


def test_api_deal_simulator():
    response = client.get("/api/simulator?target_rate=950&billable_days=218")
    assert response.status_code == 200
    data = response.json()
    assert data["target_rate_eur"] == 950.0
    assert data["billable_days"] == 218
    assert data["annual_gross_eur"] == 950.0 * 218
    assert "qualifying_contracts_count" in data


def test_api_lead_detail_and_status_update():
    leads_res = client.get("/api/leads")
    leads = leads_res.json().get("leads", [])
    if not leads:
        return
    lead_id = leads[0]["posting_id"]

    # 1. Fetch detail
    detail_res = client.get(f"/api/lead/{lead_id}")
    assert detail_res.status_code == 200
    detail = detail_res.json()
    assert detail["posting_id"] == lead_id
    assert "pitch_pack" in detail
    assert "b2b_proposal" in detail["pitch_pack"]
    assert "killer_questions" in detail["pitch_pack"]

    # 2. Update status to shortlisted
    status_res = client.post(f"/api/lead/{lead_id}/status", json={"status": "shortlisted"})
    assert status_res.status_code == 200
    assert status_res.json()["new_status"] == "shortlisted"

    # 3. Verify in detail
    updated = client.get(f"/api/lead/{lead_id}").json()
    assert updated["status"] == "shortlisted"

    # Reset back to active
    client.post(f"/api/lead/{lead_id}/status", json={"status": "active"})


def test_api_dispatch_telegram():
    leads_res = client.get("/api/leads")
    leads = leads_res.json().get("leads", [])
    if not leads:
        return
    lead_id = leads[0]["posting_id"]

    # Test dispatch dry-run
    dispatch_res = client.post(f"/api/lead/{lead_id}/dispatch-telegram", json={"dry_run": True})
    assert dispatch_res.status_code == 200
    data = dispatch_res.json()
    assert data["status"] == "ok"
    assert "alert_id" in data
    assert data["channel"] == "telegram"


def test_api_export_csv():
    res = client.get("/api/export/csv?status=all")
    assert res.status_code == 200
    assert "text/csv" in res.headers["content-type"]
    assert "posting_id,title,company" in res.text


def test_api_export_markdown():
    res = client.get("/api/export/markdown?status=all")
    assert res.status_code == 200
    assert "Apex Radar" in res.text
    assert "Alaa Eddine Roucadi" in res.text
    assert "| Fit | Tier | Role Title |" in res.text


def test_option_a_day_zero_intake_gate():
    """Verify that Option A Monastic Drafting Terminal renders on Day Zero (root without user_id)
    and stays dismissible or hidden when an explicit profile is active."""
    # 1. Day Zero visit (no user_id) -> Gate must be active and flex
    res_zero = client.get("/")
    assert res_zero.status_code == 200
    html_zero = res_zero.text

    assert 'id="day-zero-gate"' in html_zero
    assert "Day Zero Intake · Option A Monastic Terminal" in html_zero
    assert "Sophie Mercier" in html_zero
    assert "Marcus Thorne" in html_zero
    assert "Alaa Eddine Roucadi" in html_zero
    assert "Zero cloud data retention" in html_zero
    assert "Explore Radar in Universal Mode" in html_zero

    # Gate should be active (flex), not hidden pointer-events-none
    assert 'class="fixed inset-0 z-50 flex items-center justify-center' in html_zero

    # 2. Direct Calibrated visit (explicit user_id) -> Gate must be hidden pointer-events-none
    res_calibrated = client.get("/?user_id=sophie-mercier")
    assert res_calibrated.status_code == 200
    html_cal = res_calibrated.text
    assert 'class="fixed inset-0 z-50 hidden pointer-events-none items-center justify-center' in html_cal
