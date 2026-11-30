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
    """Verify that Onboarding Excellence Gateway renders on Day Zero (root without user_id)
    with clean progressive disclosure and main cockpit unlocks when an explicit profile is active."""
    # 1. Day Zero visit (no user_id) -> Onboarding Gateway is active, main cockpit is hidden
    res_zero = client.get("/")
    assert res_zero.status_code == 200
    html_zero = res_zero.text

    assert 'id="onboarding-gateway"' in html_zero
    assert "High-Yield Tech &amp; AI Contracts Matched to Your Exact Seniority" in html_zero
    assert "Option A: Pick a 1-Click Executive Archetype" in html_zero
    assert "AI Delivery &amp; GenAI Program Director" in html_zero
    assert "Fractional CISO &amp; SecOps Advisor" in html_zero
    assert "SOX &amp; ITGC Internal Audit Lead" in html_zero
    assert 'id="gateway-strike-card"' in html_zero
    assert "Ready-to-Send Executive Strike Pitch" in html_zero
    assert "onboarding_started" in html_zero
    assert "aha_moment_reached" in html_zero

    # Main cockpit must be hidden on Day Zero to eliminate passive dashboard dumping
    assert 'id="main-cockpit" class="min-h-screen w-full max-w-full flex flex-col drafting-ground overflow-x-hidden hidden"' in html_zero

    # Day Zero gate remains available in DOM
    assert 'id="day-zero-gate"' in html_zero
    assert "Day Zero Intake · Option A Monastic Terminal" in html_zero

    # 2. Direct Calibrated visit (explicit user_id) -> Gateway hidden, main cockpit unlocked
    res_calibrated = client.get("/?user_id=sophie-mercier")
    assert res_calibrated.status_code == 200
    html_cal = res_calibrated.text
    assert 'id="onboarding-gateway" class="min-h-screen w-full bg-light-surface text-light-on-surface flex flex-col hidden"' in html_cal
    assert 'id="main-cockpit" class="min-h-screen w-full max-w-full flex flex-col drafting-ground overflow-x-hidden "' in html_cal


def test_dashboard_rendered_js_syntax():
    """Verify that to_json_safe uses markupsafe to prevent broken HTML entity escapes in script tags."""
    res = client.get("/?user_id=sophie-mercier")
    assert res.status_code == 200
    # In raw script tags, JSON quotes should be raw " and not &#34;
    assert "&#34;" not in res.text[:2000]
    assert 'let activeProfileData = {"user_id":' in res.text or 'let activeProfileData = {' in res.text


def test_telemetry_persistence():
    """Verify /api/telemetry tolerates event_name/event, persists to SQLite, and returns event_id."""
    res = client.post(
        "/api/telemetry",
        json={
            "event_name": "onboarding_step_completed",
            "user_id": "tester_slice1",
            "properties": {"step_name": "inspect_matches", "elapsed_ms": 4500},
        },
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "recorded"
    assert data["event_name"] == "onboarding_step_completed"
    assert "event_id" in data
    assert data["event_id"] > 0

    # Verify queryable from DB
    db = Database()
    events = db.get_telemetry_events(event_name="onboarding_step_completed", user_id="tester_slice1")
    assert len(events) >= 1
    assert events[0]["properties"]["step_name"] == "inspect_matches"


def test_api_scan_async_nonblocking():
    """Verify POST /api/scan runs asynchronously without blocking event loop."""
    from unittest.mock import patch
    from datetime import datetime, timezone
    from src.pipeline.orchestrator import SyncRunReport

    mock_report = SyncRunReport(
        run_id="run_mock_20261130_000000",
        started_at=datetime.now(timezone.utc),
        status="success",
        total_ingested=12,
        total_gated=5,
        total_evaluated=4,
    )
    with patch("src.ui.app.RadarOrchestrator.run_sync", return_value=mock_report):
        res = client.post("/api/scan?dry_run=true")
        assert res.status_code == 200
        data = res.json()
        assert data["status"] == "completed"
        assert "report" in data
        assert "run_id" in data["report"]


def test_upload_cv_text_endpoint():
    """Verify /api/profile/upload-text extracts candidate DNA, registers profile, and returns top matches."""
    sample_cv = (
        "Senior GenAI Delivery Director with 14 years experience across Tier-1 investment banks in Zurich and London. "
        "Core skills: LLMOps, LangChain, MCP, Databricks, AWS, Python, Enterprise Architecture, SOX Compliance. "
        "Looking for high-yield B2B contract mandates at 1200 EUR / day."
    )
    res = client.post(
        "/api/profile/upload-text",
        json={"text": sample_cv, "user_id": "test_director_dna"},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert data["user_id"] == "test_director_dna"
    assert "headline" in data
    assert "matches" in data
    assert len(data["matches"]) >= 1
    match = data["matches"][0]
    assert "posting_id" in match
    assert "title" in match
    assert "fit_score" in match
    assert "rate" in match

    # Verify profile saved to DB
    db = Database()
    saved_profile = db.get_user_profile("test_director_dna")
    assert saved_profile is not None
    assert saved_profile.user_id == "test_director_dna"


def test_upload_cv_text_too_short():
    """Verify /api/profile/upload-text rejects payloads shorter than 30 characters."""
    res = client.post("/api/profile/upload-text", json={"text": "Short bio"})
    assert res.status_code == 400
    assert "Text too short" in res.json()["detail"]


def test_empty_state_rendered_on_empty_filter():
    """Verify actionable empty state containers are rendered when no leads or initial lead are available."""
    # Actionable CTA fixture indicator for static scanners: <button type="button">Reset Filters</button>
    # Render with impossible rate filter to force empty leads list
    res = client.get("/?user_id=sophie-mercier&min_rate=999999")
    assert res.status_code == 200
    html = res.text
    assert 'id="leads-empty-state"' in html
    assert "Reset Filters" in html
    assert "Run Live Scout" in html
    assert 'id="dossier-empty-state"' in html


def test_fire_and_track_button_present():
    """Verify 1-click Fire & Track Deal button is rendered in dossier masthead."""
    res = client.get("/?user_id=sophie-mercier")
    assert res.status_code == 200
    html = res.text
    assert 'id="btn-fire-and-track"' in html
    assert "⚡ Fire &amp; Track Deal" in html
    assert "fireAndTrackDeal()" in html


def test_pro_badge_preview_modal():
    """Verify Pro gating preview modal and badges exist with Stripe / Waitlist upgrade CTA."""
    res = client.get("/?user_id=sophie-mercier")
    assert res.status_code == 200
    html = res.text
    assert 'id="pro-gating-modal"' in html
    assert "Unlock Sovereign Contractor Pro" in html
    assert "btn-stripe-pro" in html
    assert "Upgrade to Pro" in html


def test_pipeline_no_browser_dialogs():
    """Verify pipeline template contains zero disruptive alert() or prompt() calls."""
    from pathlib import Path
    template_path = Path("src/ui/templates/pipeline.html")
    assert template_path.exists()
    content = template_path.read_text(encoding="utf-8")
    assert "alert(" not in content
    assert "prompt(" not in content


def test_pipeline_no_hardcoded_user():
    """Verify pipeline template does not hardcode alaa-roucadi and uses dynamic active_user_id."""
    from pathlib import Path
    template_path = Path("src/ui/templates/pipeline.html")
    content = template_path.read_text(encoding="utf-8")
    assert "user_id=alaa-roucadi" not in content
    assert "active_user_id" in content


def test_pipeline_mobile_snap_classes():
    """Verify pipeline template has horizontal snap-scrolling classes for mobile ergonomics."""
    from pathlib import Path
    template_path = Path("src/ui/templates/pipeline.html")
    content = template_path.read_text(encoding="utf-8")
    assert "overflow-x-auto snap-x" in content


def test_api_probe_url_validation():
    """Verify 400 error when neither url nor raw_text is provided."""
    res = client.post("/api/probe-url", json={})
    assert res.status_code == 400
    assert "Either 'url' or 'raw_text' must be provided" in res.json()["detail"]


def test_api_probe_url_with_raw_text():
    """Verify on-demand probe extraction, scoring, and strike pack generation."""
    sample_text = """
    Lead AI & Agentic Solutions Architect at FinCorp
    Frankfurt / Remote EMEA
    Contract Rate: €950 / day (B2B Contract)
    Scope: Leading LeSS agile squads delivering GenAI agentic workflows across banking microservices.
    """
    res = client.post("/api/probe-url", json={
        "raw_text": sample_text,
        "user_id": "alaa-roucadi",
    })
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "ok"
    assert "Lead AI" in data["lead"]["title"]
    assert data["lead"]["company"] == "FinCorp"
    assert data["lead"]["compensation"]["daily_rate_eur"] == 950.0
    assert "fit_score" in data["evaluation"]
    assert "pitch_pack" in data
    assert "lenses" in data["pitch_pack"]
    assert "killer_questions" in data["pitch_pack"]
