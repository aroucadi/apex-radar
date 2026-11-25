"""FastAPI Web Application for the Remote AI Contract Radar Dashboard."""

import sys
from pathlib import Path
from typing import Any

# Ensure project root is on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI, Query, HTTPException, Body
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

from src.pipeline.orchestrator import RadarOrchestrator
from src.storage.database import Database
from src.evaluator.proposal_generator import StrikeProposalGenerator

app = FastAPI(
    title="Remote AI Contract Radar",
    description="Executive Mandate Radar for Alaa Eddine Roucadi · Europe, MENA & Global Remote",
    version="2.0.0",
)

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Render the main interactive radar cockpit dashboard."""
    db = Database()
    stats = db.get_stats()
    leads = db.get_leads(limit=60)
    
    # Attach quick proposal pack to top leads for instant hydration
    enriched_leads = []
    for l in leads:
        lead_dict = dict(l)
        lead_dict["pitch_pack"] = StrikeProposalGenerator.generate_pitch_pack(lead_dict)
        enriched_leads.append(lead_dict)

    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "stats": stats,
            "leads": enriched_leads,
            "initial_lead": enriched_leads[0] if enriched_leads else None,
        },
    )


@app.get("/simulator", response_class=HTMLResponse)
async def simulator_page(request: Request):
    """Render the Rate Simulator & Pipeline Yield analytics screen."""
    db = Database()
    stats = db.get_stats()
    return templates.TemplateResponse(
        request=request,
        name="simulator.html",
        context={"stats": stats},
    )


@app.get("/calibration", response_class=HTMLResponse)
async def calibration_page(request: Request):
    """Render the Candidate Signal Calibration screen."""
    db = Database()
    stats = db.get_stats()
    return templates.TemplateResponse(
        request=request,
        name="calibration.html",
        context={"stats": stats},
    )


@app.get("/api/leads")
async def api_leads(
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
    """API endpoint to query contract leads with dynamic filtering."""
    db = Database()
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
async def api_lead_detail(posting_id: str):
    """API endpoint for single opportunity dossier with full strike proposal pack."""
    db = Database()
    lead = db.get_lead(posting_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    lead_dict = dict(lead)
    lead_dict["pitch_pack"] = StrikeProposalGenerator.generate_pitch_pack(lead_dict)
    return lead_dict


@app.post("/api/lead/{posting_id}/status")
async def api_update_lead_status(posting_id: str, payload: dict[str, str] = Body(...)):
    """Update pipeline workflow status (shortlisted, applied, interviewing, archived, active)."""
    status = payload.get("status", "active")
    db = Database()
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
    evaluation = MatchEvaluation(
        evaluation_id=f"eval_{posting_id[:16]}",
        posting_id=posting_id,
        fit_score=lead_dict.get("fit_score", 75),
        tier=lead_dict.get("tier", "Tier-A"),
        target_persona=lead_dict.get("target_persona", "AI Delivery Lead"),
        matched_strengths=lead_dict.get("matched_strengths", ["AI SDLC", "Scaled Agile"]),
        concerns_or_gaps=eval_dict.get("concerns_or_gaps", []),
        outreach_hook=lead_dict.get("outreach_hook", ""),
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
        contract_type="contract",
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
async def api_lead_pitch_pack(posting_id: str):
    """API endpoint dedicated to getting tailor-made executive proposals and attack questions."""
    db = Database()
    lead = db.get_lead(posting_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    pack = StrikeProposalGenerator.generate_pitch_pack(lead)
    return pack


@app.get("/api/simulator")
async def api_simulator(target_rate: float = Query(850.0, ge=400.0, le=2500.0), billable_days: int = Query(218, ge=50, le=260)):
    """Calculate commercial revenue projection based on target day rate."""
    annual_gross = target_rate * billable_days
    monthly_gross = annual_gross / 12.0
    db = Database()
    matching_contracts = db.get_leads(min_rate=target_rate, limit=200)
    return {
        "target_rate_eur": target_rate,
        "billable_days": billable_days,
        "annual_gross_eur": round(annual_gross, 2),
        "monthly_gross_eur": round(monthly_gross, 2),
        "qualifying_contracts_count": len(matching_contracts),
    }


@app.get("/api/stats")
async def api_stats():
    """API endpoint for pipeline telemetry stats."""
    db = Database()
    return db.get_stats()


@app.post("/api/scan")
async def api_trigger_scan(dry_run: bool = True):
    """Trigger a radar sync scan."""
    orchestrator = RadarOrchestrator()
    report = orchestrator.run_sync(dry_run=dry_run)
    return {"status": "completed", "report": report.model_dump()}


@app.get("/api/export/csv")
async def api_export_csv(
    status: str = Query("all", description="all, shortlisted, active, applied"),
    tier: str = Query("all", description="all, Tier-A, Tier-B"),
):
    """Export pipeline leads as CSV."""
    import csv
    import io
    from fastapi.responses import Response

    db = Database()
    leads = db.get_leads(
        status=None if status == "all" else status,
        tier=None if tier == "all" else tier,
        limit=500,
    )

    output = io.StringIO()
    writer = csv.writer(output)
    writer.writerow([
        "posting_id", "title", "company", "region", "daily_rate_eur",
        "original_rate", "fit_score", "tier", "status", "target_persona", "url", "outreach_hook"
    ])

    for l in leads:
        writer.writerow([
            l.get("posting_id", ""),
            l.get("title", ""),
            l.get("company", ""),
            l.get("region", ""),
            l.get("daily_rate_eur", ""),
            l.get("original_rate_str", ""),
            l.get("fit_score", 0),
            l.get("tier", ""),
            l.get("status", ""),
            l.get("target_persona", ""),
            l.get("url", ""),
            l.get("outreach_hook", ""),
        ])

    return Response(
        content=output.getvalue(),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename=apex_radar_export_{status}.csv"},
    )


@app.get("/api/export/markdown")
async def api_export_markdown(
    status: str = Query("all", description="all, shortlisted, active"),
):
    """Export pipeline leads as a structured markdown briefing doc."""
    from fastapi.responses import PlainTextResponse

    db = Database()
    leads = db.get_leads(
        status=None if status == "all" else status,
        limit=200,
    )

    lines = [
        "# Apex Radar · Remote AI Contract Pipeline Dossier",
        f"**Target Candidate**: Alaa Eddine Roucadi | Technical Delivery Lead & Agile Coach",
        f"**Scope**: Europe/UK, GCC/MENA & Global Remote Contracts (≥ €700/day target)",
        f"**Export Status Filter**: `{status}` | **Lead Count**: {len(leads)}",
        "",
        "| Fit | Tier | Role Title | Client / Org | Region | Day Rate (EUR) | Action Link |",
        "| :---: | :---: | :--- | :--- | :---: | :---: | :--- |",
    ]

    for l in leads:
        rate = f"€{l['daily_rate_eur']:.0f}/d" if l.get("daily_rate_eur") else "Negotiable"
        score = l.get("fit_score", 0)
        lines.append(
            f"| {score}% | {l.get('tier', 'N/A')} | {l.get('title', '')} | {l.get('company', '')} | {l.get('region', '').upper()} | {rate} | [Open Mandate]({l.get('url', '#')}) |"
        )

    lines.append("")
    lines.append("## Executive Outreach Angles")
    for l in leads[:10]:
        lines.append(f"### {l.get('title')} ({l.get('company')})")
        lines.append(f"- **Rate**: €{l.get('daily_rate_eur', 0):.0f}/day · **Region**: {l.get('region', '').upper()}")
        lines.append(f"- **Persona**: {l.get('target_persona', 'AI Delivery Lead')}")
        lines.append(f"> \"{l.get('outreach_hook', 'N/A')}\"")
        lines.append("")

    return PlainTextResponse(
        content="\n".join(lines),
        headers={"Content-Disposition": f"attachment; filename=apex_radar_briefing_{status}.md"},
    )
