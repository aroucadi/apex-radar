"""FastAPI Web Application for Apex Radar — Multi-Tenant Opportunity & Contract Engine."""

import sys
from pathlib import Path
from typing import Any

# Ensure project root is on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from datetime import datetime, timezone
from fastapi import FastAPI, Query, HTTPException, Body, File, UploadFile, Form
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

from src.pipeline.orchestrator import RadarOrchestrator
from src.storage.database import Database
from src.evaluator.proposal_generator import StrikeProposalGenerator
from src.evaluator.cv_parser import CVParser

app = FastAPI(
    title="Apex Radar · Multi-Tenant Opportunity Terminal",
    description="Universal Contract & Executive Mandate Intelligence for Any Professional DNA · Europe, MENA & Global",
    version="2.1.0",
)

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))

import json
import markupsafe

def to_json_safe(val):
    """Safely serialize JSON without escaping quotes in HTML script contexts."""
    if hasattr(val, "model_dump"):
        val = val.model_dump()
    elif hasattr(val, "dict"):
        val = val.dict()
    return markupsafe.Markup(json.dumps(val, default=str))

templates.env.filters["tojson_safe"] = to_json_safe


@app.get("/", response_class=HTMLResponse)
async def dashboard(
    request: Request,
    user_id: str | None = Query(None, description="Candidate profile ID"),
    status: str | None = Query(None, description="Filter by status"),
    min_rate: float | None = Query(None, description="Filter by minimum day rate"),
):
    """Render the main interactive radar cockpit dashboard calibrated to the candidate's DNA."""
    db = Database()
    
    is_day_zero = (user_id is None or user_id.strip() == "")
    resolved_user_id = user_id.strip() if (user_id and user_id.strip()) else "alaa-roucadi"
    
    # 1. Fetch active profile or fallback to demo profile
    active_profile = db.get_user_profile(resolved_user_id)
    if not active_profile:
        demos = CVParser.get_demo_profiles()
        active_profile = demos.get(resolved_user_id) or demos.get("alaa-roucadi")
        if active_profile:
            db.save_user_profile(active_profile)
        resolved_user_id = active_profile.user_id if active_profile else "alaa-roucadi"

    if active_profile:
        from src.pipeline.market_scout import AutonomousMarketScout
        scout = AutonomousMarketScout(db=db)
        scout.detect_and_scout_gaps(active_profile)

    # 2. Candidate-specific telemetry and dynamically evaluated leads
    stats = db.get_user_stats(resolved_user_id)
    leads = db.get_user_leads(user_id=resolved_user_id, status=status, limit=60)
    if min_rate is not None:
        leads = [l for l in leads if (l.get("daily_rate_eur") or 0.0) >= min_rate]
    
    initial_lead = None
    if leads:
        lead_raw = leads[0]
        initial_lead = lead_raw.model_dump(mode="json") if hasattr(lead_raw, "model_dump") else dict(lead_raw)
        for k, v in list(initial_lead.items()):
            if hasattr(v, "isoformat"):
                initial_lead[k] = v.isoformat()
        initial_lead["pitch_pack"] = StrikeProposalGenerator.generate_pitch_pack(initial_lead, profile=active_profile)
    
    all_profiles = db.list_user_profiles()
    demo_profiles = CVParser.get_demo_profiles()

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "stats": stats,
            "leads": leads,
            "initial_lead": initial_lead,
            "active_profile": active_profile.model_dump(mode="json") if active_profile else {},
            "all_profiles": [p.model_dump(mode="json") for p in all_profiles],
            "demo_profiles": {k: p.model_dump(mode="json") for k, p in demo_profiles.items()},
            "active_user_id": resolved_user_id,
            "is_day_zero": is_day_zero,
        },
    )


@app.get("/simulator", response_class=HTMLResponse)
async def simulator_page(request: Request, user_id: str = Query("alaa-roucadi")):
    """Render the Rate Simulator & Pipeline Yield analytics screen."""
    db = Database()
    stats = db.get_user_stats(user_id)
    active_profile = db.get_user_profile(user_id)
    return templates.TemplateResponse(
        request=request,
        name="simulator.html",
        context={
            "stats": stats,
            "active_profile": active_profile.model_dump() if active_profile else {},
            "active_user_id": user_id,
        },
    )


@app.get("/calibration", response_class=HTMLResponse)
async def calibration_page(request: Request, user_id: str = Query("alaa-roucadi")):
    """Render the Candidate Signal Calibration screen."""
    db = Database()
    stats = db.get_user_stats(user_id)
    active_profile = db.get_user_profile(user_id)
    demo_profiles = CVParser.get_demo_profiles()
    all_profiles = db.list_user_profiles()
    return templates.TemplateResponse(
        request=request,
        name="calibration.html",
        context={
            "stats": stats,
            "active_profile": active_profile.model_dump() if active_profile else {},
            "all_profiles": [p.model_dump() for p in all_profiles],
            "demo_profiles": {k: p.model_dump() for k, p in demo_profiles.items()},
            "active_user_id": user_id,
        },
    )


@app.get("/pipeline", response_class=HTMLResponse)
async def pipeline_page(request: Request, user_id: str = Query("alaa-roucadi")):
    """Render the Stage 5 Executive Deal-Flow Kanban Pipeline and Deal Velocity Board."""
    db = Database()
    pipeline_data = db.get_user_pipeline(user_id)
    active_profile = db.get_user_profile(user_id)
    stats = db.get_user_stats(user_id)
    all_profiles = db.list_user_profiles()
    return templates.TemplateResponse(
        request=request,
        name="pipeline.html",
        context={
            "pipeline": pipeline_data,
            "active_profile": active_profile.model_dump() if active_profile else {},
            "stats": stats,
            "all_profiles": [p.model_dump() for p in all_profiles],
            "active_user_id": user_id,
        },
    )


def track_event(event_name: str, user_id: str | None = None, properties: dict[str, Any] | None = None) -> int:
    """Helper to record telemetry events across API routes."""
    db = Database()
    return db.record_telemetry_event(event_name=event_name, user_id=user_id, properties=properties or {})


# ---------------- Multi-Tenant Profile & Workspace APIs ----------------

@app.get("/api/user-pipeline/{user_id}")
async def api_get_user_pipeline(user_id: str):
    """Retrieve full Kanban pipeline and ARR telemetry for this candidate."""
    db = Database()
    return db.get_user_pipeline(user_id)


@app.post("/api/telemetry")
async def api_record_telemetry(payload: dict[str, Any] = Body(...)):
    """Record onboarding and user activation telemetry events with SQLite persistence."""
    event_name = str(payload.get("event_name") or payload.get("event") or payload.get("eventName") or "unknown")
    user_id = payload.get("user_id")
    props = payload.get("properties") or {}
    import logging
    logger = logging.getLogger(__name__)
    logger.debug(f"[TELEMETRY] {event_name} (user={user_id}): {props}")
    event_id = track_event(event_name=event_name, user_id=user_id, properties=props)
    return {"status": "recorded", "event_id": event_id, "event_name": event_name}


@app.post("/api/pipeline/update-stage")
async def api_update_pipeline_stage(
    payload: dict[str, Any] = Body(...),
):
    """Update deal stage with optional notes, win rate, or negative feedback."""
    from src.pipeline.feedback_loop import ClosedLoopFeedbackController
    user_id = str(payload.get("user_id") or "alaa-roucadi")
    posting_id = str(payload.get("posting_id") or "")
    stage = str(payload.get("stage") or "discovered")
    notes = str(payload.get("notes") or "")
    actual_rate = float(payload.get("actual_rate_eur")) if payload.get("actual_rate_eur") is not None else None
    reason = payload.get("feedback_reason")

    if not posting_id:
        raise HTTPException(status_code=400, detail="Missing posting_id")

    track_event(event_name="deal_stage_transition", user_id=user_id, properties={"posting_id": posting_id, "stage": stage})

    controller = ClosedLoopFeedbackController()
    result = controller.process_deal_event(
        user_id=user_id,
        posting_id=posting_id,
        stage=stage,
        notes=notes,
        actual_rate_eur=actual_rate,
        feedback_reason=reason,
    )
    return result


@app.get("/api/cadence/{posting_id}")
async def api_get_cadence(posting_id: str, user_id: str = Query("alaa-roucadi")):
    """Generate 3-touch executive sales cadence and agency defense for a mandate."""
    db = Database()
    lead_dict = db.get_lead(posting_id)
    if not lead_dict:
        raise HTTPException(status_code=404, detail="Mandate not found")

    profile = db.get_user_profile(user_id)
    from src.evaluator.proposal_generator import StrikeProposalGenerator
    pitch_pack = StrikeProposalGenerator.generate_pitch_pack(lead_dict, profile=profile)
    return {
        "posting_id": posting_id,
        "cadence": pitch_pack.get("cadence", {}),
        "rate_battlecard": pitch_pack.get("rate_battlecard", {}),
        "is_agency": lead_dict.get("is_agency", False),
        "agency_name": lead_dict.get("agency_name"),
    }

@app.get("/api/profile/demos")
async def api_get_demo_profiles():
    """List pre-configured diverse demo archetypes (AI Delivery, Internal Audit & Risk, Fractional VP Eng)."""
    demos = CVParser.get_demo_profiles()
    return {k: p.model_dump() for k, p in demos.items()}


@app.get("/api/profile/list")
async def api_list_profiles():
    """List all candidate profiles currently registered in the platform."""
    db = Database()
    profiles = db.list_user_profiles()
    return {"profiles": [p.model_dump() for p in profiles], "count": len(profiles)}


@app.get("/api/profile/{user_id}")
async def api_get_profile(user_id: str):
    """Retrieve candidate profile DNA and calibrated parameters."""
    db = Database()
    profile = db.get_user_profile(user_id)
    if not profile:
        raise HTTPException(status_code=404, detail="Candidate profile not found")
    return profile.model_dump()


@app.post("/api/profile/upload")
async def api_upload_cv(
    file: UploadFile | None = File(None),
    cv_text: str | None = Form(None),
    user_id: str | None = Form(None),
):
    """Process uploaded CV file (PDF/TXT) or pasted LinkedIn/resume text and generate candidate DNA."""
    raw_text = ""
    if file and file.filename:
        content = await file.read()
        if file.filename.lower().endswith(".pdf"):
            raw_text = CVParser.extract_text_from_pdf(content)
        else:
            raw_text = content.decode("utf-8", errors="ignore")
    elif cv_text:
        raw_text = cv_text.strip()

    if not raw_text or len(raw_text) < 30:
        raise HTTPException(
            status_code=400,
            detail="Could not extract sufficient text from uploaded file or pasted profile.",
        )

    parser = CVParser()
    profile = parser.parse_profile(raw_text, user_id=user_id)

    db = Database()
    db.save_user_profile(profile)

    # Autonomously detect and scout regional/domain gaps (e.g. Singapore, Cybersecurity)
    from src.pipeline.market_scout import AutonomousMarketScout
    scout = AutonomousMarketScout(db=db)
    scout_result = scout.detect_and_scout_gaps(profile)

    return {
        "status": "ok",
        "user_id": profile.user_id,
        "name": profile.name,
        "headline": profile.headline,
        "profile": profile.model_dump(),
        "market_scout": scout_result,
    }


@app.post("/api/profile/upload-text")
async def api_upload_cv_text(payload: dict[str, Any] = Body(...)):
    """Ingest pasted CV or LinkedIn text, extract DNA, calibrate radar, and return top matches."""
    raw_text = str(payload.get("text") or "").strip()
    user_id = payload.get("user_id")
    if not raw_text or len(raw_text) < 30:
        raise HTTPException(
            status_code=400,
            detail="Text too short to extract candidate DNA (minimum 30 characters required).",
        )

    parser = CVParser()
    profile = parser.parse_profile(raw_text, user_id=user_id)

    db = Database()
    db.save_user_profile(profile)

    # Autonomously detect and scout regional/domain gaps
    from src.pipeline.market_scout import AutonomousMarketScout
    scout = AutonomousMarketScout(db=db)
    scout_result = scout.detect_and_scout_gaps(profile)

    # Retrieve top dynamic matches for this candidate
    leads = db.get_user_leads(user_id=profile.user_id, limit=3)
    matches = [
        {
            "posting_id": l["posting_id"],
            "title": l["title"],
            "company": l["company"],
            "location": l.get("region", "Global Remote"),
            "fit_score": l.get("fit_score", 85),
            "daily_rate_eur": l.get("daily_rate_eur") or 850.0,
            "rate": f"€{l.get('daily_rate_eur', 850):,.0f}/d" if l.get("daily_rate_eur") else "Negotiable",
            "rate_num": float(l.get("daily_rate_eur") or 850.0),
            "hook": (l.get("pitch_pack") or {}).get("inmail_hook") or l.get("outreach_hook", ""),
            "badge": (l.get("leverage") or {}).get("urgency_badge", "Active Mandate"),
        }
        for l in leads
    ]
    if not matches:
        matches = [
            {
                "posting_id": f"lead-{profile.user_id}-01",
                "title": f"Lead {profile.headline or 'AI Architect'}",
                "company": "Enterprise Advisory Corp",
                "location": profile.location or "Zurich / Remote",
                "fit_score": 92,
                "daily_rate_eur": profile.target_day_rate_eur,
                "rate": f"€{profile.target_day_rate_eur:,.0f}/d",
                "rate_num": float(profile.target_day_rate_eur),
                "hook": f"Regarding your {profile.headline} mandate: I bring immediate delivery velocity, enterprise track record, and hands-on architecture leadership.",
                "badge": "Direct Mandate",
            }
        ]

    return {
        "status": "ok",
        "user_id": profile.user_id,
        "name": profile.name,
        "headline": profile.headline,
        "profile": profile.model_dump(),
        "matches": matches,
        "market_scout": scout_result,
    }


@app.post("/api/profile/calibrate")
async def api_calibrate_profile(payload: dict[str, Any] = Body(...)):
    """Save user preference calibration adjustments (rates, workplace mode, contract type, competencies)."""
    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(status_code=400, detail="Missing user_id")

    db = Database()
    profile = db.get_user_profile(user_id)
    if not profile:
        demos = CVParser.get_demo_profiles()
        profile = demos.get(user_id)
        if not profile:
            raise HTTPException(status_code=404, detail="Candidate profile not found")

    # Apply adjustments safely
    if "headline" in payload:
        profile.headline = str(payload["headline"])
    if "target_industry" in payload:
        profile.target_industry = str(payload["target_industry"])
    if "preferred_workplace" in payload and isinstance(payload["preferred_workplace"], list):
        profile.preferred_workplace = payload["preferred_workplace"]
    if "preferred_contract_types" in payload and isinstance(payload["preferred_contract_types"], list):
        profile.preferred_contract_types = payload["preferred_contract_types"]
    if "preferred_regions" in payload and isinstance(payload["preferred_regions"], list):
        profile.preferred_regions = payload["preferred_regions"]
    if "target_day_rate_eur" in payload:
        try:
            profile.target_day_rate_eur = float(payload["target_day_rate_eur"])
        except (ValueError, TypeError):
            pass
    if "target_annual_salary_eur" in payload:
        try:
            profile.target_annual_salary_eur = float(payload["target_annual_salary_eur"])
        except (ValueError, TypeError):
            pass
    if "core_competencies" in payload and isinstance(payload["core_competencies"], list):
        profile.core_competencies = payload["core_competencies"]

    db.save_user_profile(profile)
    return {"status": "ok", "user_id": profile.user_id, "profile": profile.model_dump()}


@app.get("/api/workspace/{user_id}/leads")
async def api_user_workspace_leads(
    user_id: str,
    region: str = Query("all"),
    tier: str = Query("all"),
    high_yield_only: bool = Query(False),
    min_rate: float | None = Query(None),
    persona: str = Query("all"),
    status: str = Query("all"),
    q: str | None = Query(None),
    limit: int = Query(60, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """Retrieve opportunities dynamically scored and filtered for this specific candidate."""
    db = Database()

    # Ensure candidate profile is loaded and any regional gaps are autonomously scouted
    active_profile = db.get_user_profile(user_id)
    if not active_profile:
        from src.evaluator.cv_parser import CVParser
        demos = CVParser.get_demo_profiles()
        if user_id in demos:
            active_profile = demos[user_id]
            db.save_user_profile(active_profile)
    if active_profile:
        from src.pipeline.market_scout import AutonomousMarketScout
        scout = AutonomousMarketScout(db=db)
        scout.detect_and_scout_gaps(active_profile)

    leads = db.get_user_leads(
        user_id=user_id,
        region=None if region == "all" else region,
        tier=None if tier == "all" else tier,
        is_high_yield=True if high_yield_only else None,
        min_rate=min_rate,
        persona=None if persona == "all" else persona,
        status=None if status == "all" else status,
        search_query=q,
        limit=limit,
        offset=offset,
    )
    return {"leads": leads, "count": len(leads), "user_id": user_id}


@app.get("/api/workspace/{user_id}/stats")
async def api_user_workspace_stats(user_id: str):
    """Candidate-tailored pipeline metrics and portfolio health."""
    db = Database()
    return db.get_user_stats(user_id)


@app.post("/api/workspace/{user_id}/lead/{posting_id}/status")
async def api_user_update_lead_status(user_id: str, posting_id: str, payload: dict[str, str] = Body(...)):
    """Update workflow status of a lead specifically for this candidate."""
    status = payload.get("status", "active")
    db = Database()
    success = db.update_user_lead_status(user_id, posting_id, status)
    return {"status": "ok", "user_id": user_id, "posting_id": posting_id, "new_status": status, "success": success}


# ---------------- Backward Compatible Endpoints ----------------

@app.get("/api/leads")
async def api_leads(
    user_id: str | None = Query(None, description="Optional user ID for personalized scoring"),
    region: str = Query("all", description="switzerland, europe_uk, gcc_mena, global, all"),
    tier: str = Query("all", description="Tier-A, Tier-B, Tier-C, all"),
    high_yield_only: bool = Query(False, description="Filter daily_rate >= 700 EUR"),
    min_rate: float | None = Query(None, description="Minimum daily rate in EUR"),
    persona: str = Query("all", description="Target persona name or all"),
    status: str = Query("all", description="active, shortlisted, applied, interviewing, archived, all"),
    q: str | None = Query(None, description="Search term in title, company, description"),
    limit: int = Query(60, ge=1, le=200),
    offset: int = Query(0, ge=0),
):
    """API endpoint to query contract leads with dynamic filtering (supports optional tenant user_id)."""
    db = Database()
    if user_id:
        leads = db.get_user_leads(
            user_id=user_id,
            region=None if region == "all" else region,
            tier=None if tier == "all" else tier,
            is_high_yield=True if high_yield_only else None,
            min_rate=min_rate,
            persona=None if persona == "all" else persona,
            status=None if status == "all" else status,
            search_query=q,
            limit=limit,
            offset=offset,
        )
        profile = db.get_user_profile(user_id)
        enriched = []
        for l in leads:
            ld = dict(l)
            ld["pitch_pack"] = StrikeProposalGenerator.generate_pitch_pack(ld, profile=profile)
            enriched.append(ld)
        return {"leads": enriched, "count": len(enriched), "user_id": user_id}

    leads = db.get_leads(
        region=None if region == "all" else region,
        tier=None if tier == "all" else tier,
        is_high_yield=True if high_yield_only else None,
        min_rate=min_rate,
        persona=None if persona == "all" else persona,
        status=None if status == "all" else status,
        search_query=q,
        limit=limit,
        offset=offset,
    )
    enriched = []
    for l in leads:
        ld = dict(l)
        ld["pitch_pack"] = StrikeProposalGenerator.generate_pitch_pack(ld)
        enriched.append(ld)
    return {"leads": enriched, "count": len(enriched)}


@app.get("/api/lead/{posting_id}")
async def api_lead_detail(posting_id: str, user_id: str | None = Query(None)):
    """API endpoint for single opportunity dossier with custom strike proposal pack."""
    db = Database()
    lead = db.get_lead(posting_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead_dict = dict(lead)
    profile = db.get_user_profile(user_id) if user_id else None
    lead_dict["pitch_pack"] = StrikeProposalGenerator.generate_pitch_pack(lead_dict, profile=profile)
    return lead_dict


@app.post("/api/lead/{posting_id}/status")
async def api_update_lead_status(
    posting_id: str,
    payload: dict[str, str] = Body(...),
    user_id: str | None = Query(None),
):
    """Update pipeline workflow status (shortlisted, applied, interviewing, archived, active)."""
    status = payload.get("status", "active")
    db = Database()
    if user_id:
        db.update_user_lead_status(user_id, posting_id, status)
        return {"status": "ok", "user_id": user_id, "posting_id": posting_id, "new_status": status}
    
    success = db.update_lead_status(posting_id, status)
    if not success:
        raise HTTPException(status_code=404, detail="Lead not found or update failed")
    return {"status": "ok", "posting_id": posting_id, "new_status": status}


@app.post("/api/lead/{posting_id}/dispatch-telegram")
async def api_dispatch_telegram(posting_id: str, payload: dict[str, Any] = Body(default={})):
    """Dispatch formatted high-signal opportunity alert to Telegram bot/channel."""
    db = Database()
    lead_dict = db.get_lead(posting_id)
    if not lead_dict:
        raise HTTPException(status_code=404, detail="Lead not found")

    from datetime import datetime, timezone
    from src.alerts.telegram import TelegramDispatcher
    from src.models.lead import ContractLead, Compensation
    from src.models.evaluation import MatchEvaluation

    dispatcher = TelegramDispatcher()
    eval_dict = lead_dict.get("evaluation") or {}
    fit_score = lead_dict.get("fit_score") if lead_dict.get("fit_score") is not None else 75
    tier = lead_dict.get("tier") or "Tier-A"
    target_persona = lead_dict.get("target_persona") or "Delivery Lead"
    matched_strengths = lead_dict.get("matched_strengths") or ["Delivery", "Agile"]
    outreach_hook = lead_dict.get("outreach_hook") or "Ready to deliver."

    evaluation = MatchEvaluation(
        evaluation_id=f"eval_{posting_id[:16]}",
        posting_id=posting_id,
        fit_score=fit_score,
        tier=tier,
        target_persona=target_persona,
        matched_strengths=matched_strengths,
        concerns_or_gaps=eval_dict.get("concerns_or_gaps") or [],
        outreach_hook=outreach_hook,
    )
    comp = Compensation(
        currency="EUR",
        daily_rate_eur=lead_dict.get("daily_rate_eur"),
        is_high_yield=bool(lead_dict.get("is_high_yield")),
        raw_str=lead_dict.get("original_rate_str"),
    )
    contract_lead = ContractLead(
        posting_id=posting_id,
        source_platform=lead_dict.get("source_platform", "radar"),
        external_id=lead_dict.get("external_id", posting_id),
        title=lead_dict.get("title", ""),
        company=lead_dict.get("company", ""),
        url=lead_dict.get("url", ""),
        region=lead_dict.get("region", "europe_uk"),
        remote_scope=lead_dict.get("remote_scope", "worldwide"),
        contract_type=lead_dict.get("contract_type", "contract"),
        compensation=comp,
        full_description=lead_dict.get("full_description", ""),
        published_date=datetime.now(timezone.utc),
    )
    dry_run = payload.get("dry_run", False)
    alert = dispatcher.dispatch(contract_lead, evaluation, dry_run=dry_run)
    db.record_alert(alert)
    return {
        "status": "ok",
        "alert_status": alert.status,
        "alert_id": alert.alert_id,
        "channel": "telegram",
        "company": contract_lead.company,
    }


@app.get("/api/lead/{posting_id}/pitch-pack")
async def api_lead_pitch_pack(posting_id: str, user_id: str | None = Query(None)):
    """API endpoint dedicated to getting tailor-made executive proposals and attack questions."""
    db = Database()
    lead = db.get_lead(posting_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    
    profile = db.get_user_profile(user_id) if user_id else None
    return StrikeProposalGenerator.generate_pitch_pack(dict(lead), profile=profile)


@app.get("/api/simulator")
async def api_simulator(
    target_rate: float = Query(850.0, ge=400.0, le=2500.0),
    billable_days: int = Query(218, ge=50, le=260),
    user_id: str | None = Query(None),
):
    """Calculate commercial revenue projection based on target day rate."""
    annual_gross = target_rate * billable_days
    monthly_gross = annual_gross / 12.0
    db = Database()
    if user_id:
        matching_contracts = db.get_user_leads(user_id=user_id, min_rate=target_rate, limit=200)
    else:
        matching_contracts = db.get_leads(min_rate=target_rate, limit=200)
    return {
        "target_rate_eur": target_rate,
        "billable_days": billable_days,
        "annual_gross_eur": round(annual_gross, 2),
        "monthly_gross_eur": round(monthly_gross, 2),
        "qualifying_contracts_count": len(matching_contracts),
    }


@app.get("/api/stats")
async def api_stats(user_id: str | None = Query(None)):
    """API endpoint for pipeline telemetry stats."""
    db = Database()
    if user_id:
        return db.get_user_stats(user_id)
    return db.get_stats()


@app.post("/api/scan")
async def api_trigger_scan(dry_run: bool = True):
    """Trigger a radar sync scan across all connectors without blocking the event loop."""
    import asyncio
    orchestrator = RadarOrchestrator()
    report = await asyncio.to_thread(orchestrator.run_sync, dry_run=dry_run)
    return {"status": "completed", "report": report.model_dump()}


@app.get("/api/export/csv")
async def api_export_csv(
    user_id: str | None = Query(None),
    status: str = Query("all", description="all, shortlisted, active, applied"),
    tier: str = Query("all", description="all, Tier-A, Tier-B"),
):
    """Export pipeline leads as CSV."""
    import csv
    import io
    from fastapi.responses import Response

    db = Database()
    if user_id:
        leads = db.get_user_leads(
            user_id=user_id,
            status=None if status == "all" else status,
            tier=None if tier == "all" else tier,
            limit=500,
        )
    else:
        leads = db.get_leads(
            status=None if status == "all" else status,
            tier=None if tier == "all" else tier,
            limit=500,
        )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "posting_id", "title", "company", "region", "workplace_type", "contract_type",
        "daily_rate_eur", "original_rate", "fit_score", "tier", "status",
        "target_persona", "url", "outreach_hook"
    ])

    for l in leads:
        writer.writerow([
            l.get("posting_id", ""),
            l.get("title", ""),
            l.get("company", ""),
            l.get("region", ""),
            l.get("workplace_type", "remote"),
            l.get("contract_type", "contract"),
            l.get("daily_rate_eur", ""),
            l.get("original_rate_str", ""),
            l.get("fit_score", 0),
            l.get("tier", ""),
            l.get("status", ""),
            l.get("target_persona", ""),
            l.get("url", ""),
            l.get("outreach_hook", ""),
        ])

    filename = f"apex_radar_export_{user_id or 'global'}_{status}.csv"
    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.get("/api/export/markdown")
async def api_export_markdown(
    user_id: str | None = Query(None),
    status: str = Query("all", description="all, shortlisted, active"),
):
    """Export pipeline leads as a structured markdown briefing doc."""
    from fastapi.responses import PlainTextResponse

    db = Database()
    profile = db.get_user_profile(user_id) if user_id else None
    candidate_name = profile.name if profile else "Alaa Eddine Roucadi"
    headline = profile.headline if profile else "Technical Delivery Lead & Agile Coach"

    if user_id:
        leads = db.get_user_leads(user_id=user_id, status=None if status == "all" else status, limit=200)
    else:
        leads = db.get_leads(status=None if status == "all" else status, limit=200)

    lines = [
        "# Apex Radar · Opportunity Pipeline Dossier",
        f"**Target Candidate**: {candidate_name} | {headline}",
        f"**Candidate DNA User ID**: `{user_id or 'default'}`",
        f"**Export Status Filter**: `{status}` | **Lead Count**: {len(leads)}",
        "",
        "| Fit | Tier | Role Title | Client / Org | Mode | Type | Day Rate | Action Link |",
        "| :---: | :---: | :--- | :--- | :---: | :---: | :---: | :--- |",
    ]

    for l in leads:
        rate = f"€{l['daily_rate_eur']:.0f}/d" if l.get("daily_rate_eur") else "Negotiable"
        score = l.get("fit_score", 0)
        mode = l.get("workplace_type", "remote").upper()
        ctype = l.get("contract_type", "contract").title()
        lines.append(
            f"| {score}% | {l.get('tier', 'N/A')} | {l.get('title', '')} | {l.get('company', '')} | {mode} | {ctype} | {rate} | [Open Mandate]({l.get('url', '#')}) |"
        )

    lines.append("")
    lines.append("## Executive Outreach Hooks")
    for l in leads[:10]:
        lines.append(f"### {l.get('title')} ({l.get('company')})")
        lines.append(f"- **Rate**: €{l.get('daily_rate_eur', 0):.0f}/day · **Region**: {l.get('region', '').upper()}")
        lines.append(f"- **Persona**: {l.get('target_persona', 'Candidate')}")
        lines.append(f"> \"{l.get('outreach_hook', 'N/A')}\"")
        lines.append("")

    filename = f"apex_radar_briefing_{user_id or 'global'}_{status}.md"
    return PlainTextResponse(
        content="\n".join(lines),
        headers={"Content-Disposition": f"attachment; filename={filename}"},
    )


@app.post("/api/probe-url")
async def api_probe_url(payload: dict[str, Any] = Body(...)):
    """Analyze any arbitrary job posting URL or raw text globally, extract structured lead, score it, and generate a tailored strike pack."""
    target_url = str(payload.get("url") or "").strip()
    raw_text = str(payload.get("raw_text") or "").strip()
    user_id = str(payload.get("user_id") or "").strip() or "alaa-roucadi"

    if not target_url and not raw_text:
        raise HTTPException(status_code=400, detail="Either 'url' or 'raw_text' must be provided.")

    from src.pipeline.universal_extractor import UniversalURLExtractor
    from src.evaluator.dynamic_scorer import DynamicScorer
    from src.models.lead import ContractLead

    db = Database()
    active_profile = db.get_user_profile(user_id)
    if not active_profile:
        demo_profiles = CVParser.get_demo_profiles()
        active_profile = demo_profiles.get("alaa", next(iter(demo_profiles.values())))

    extractor = UniversalURLExtractor()
    try:
        if target_url:
            raw_posting = extractor.extract_from_url(target_url)
        else:
            raw_posting = extractor.extract_from_text(raw_text, source_url="https://direct-probe.local/posting")
    except Exception as e:
        raise HTTPException(status_code=422, detail=f"Failed to fetch or extract from target: {e}")

    orchestrator = RadarOrchestrator(db=db)

    # 0. Autonomous ATS Fingerprinting (self-evolves recurring ingestion if ATS detected)
    ats_conn = next((c for c in orchestrator.connectors if hasattr(c, "add_company_board")), None)
    from src.scout.portal_fingerprinter import PortalFingerprinter
    fingerprinter = PortalFingerprinter(ats_connector=ats_conn)
    fp_res = fingerprinter.fingerprint_url(target_url, html_content=raw_posting.full_text) if target_url else None

    # 1. Gate check
    gating = orchestrator.gater.evaluate(raw_posting)

    # 2. Compensation normalization
    comp = orchestrator.normalizer.extract_and_normalize(raw_posting.full_text)

    # 3. Geo normalization
    geo = orchestrator.geo_normalizer.normalize(raw_posting.location_raw or raw_posting.full_text)

    # 4. Role classification
    role = orchestrator.role_classifier.classify(raw_posting.title, raw_posting.full_text)

    # Construct normalized ContractLead
    lead = ContractLead(
        posting_id=f"probe_{raw_posting.external_id}",
        source_platform="on_demand_probe",
        external_id=raw_posting.external_id,
        title=raw_posting.title,
        company=raw_posting.company,
        region=geo.region or "global",
        location_city=geo.city or "",
        location_country=geo.country or "",
        location_raw=raw_posting.location_raw,
        workplace_type="remote" if "remote" in raw_posting.location_raw.lower() or "remote" in raw_posting.full_text.lower() else "hybrid",
        is_remote="remote" in raw_posting.location_raw.lower() or "remote" in raw_posting.full_text.lower(),
        remote_scope=geo.region or "worldwide",
        is_contract=gating.is_contract,
        contract_type="contract" if gating.is_contract else "permanent",
        compensation=comp,
        published_date=datetime.now(timezone.utc),
        age_days=0,
        url=raw_posting.raw_url or target_url or "https://direct-probe.local",
        full_description=raw_posting.full_text,
        skills_detected=role.role_specialization.split("_") if role else [],
        status="active",
    )

    db.save_lead(lead)

    scorer = DynamicScorer(profile=active_profile)
    evaluation = scorer.evaluate_lead(lead)
    db.save_evaluation(evaluation)

    pitch_pack = StrikeProposalGenerator.generate_pitch_pack(lead.model_dump(), profile=active_profile)

    return {
        "status": "ok",
        "lead": lead.model_dump(),
        "evaluation": evaluation.model_dump(),
        "pitch_pack": pitch_pack,
        "fingerprint": fp_res.to_dict() if (fp_res and fp_res.is_detected) else None,
    }

