"""FastAPI Web Application for the Remote AI Contract Radar Dashboard."""

import sys
from pathlib import Path

# Ensure project root is on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from fastapi import FastAPI, Query, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.requests import Request

from src.pipeline.orchestrator import RadarOrchestrator
from src.storage.database import Database

app = FastAPI(
    title="Remote AI Contract Radar",
    description="High-Ticket Contract & Freelance Opportunity Engine for Europe, MENA & Global Tech",
    version="1.0.0",
)

TEMPLATES_DIR = Path(__file__).resolve().parent / "templates"
templates = Jinja2Templates(directory=str(TEMPLATES_DIR))


@app.get("/", response_class=HTMLResponse)
async def dashboard(request: Request):
    """Render the main interactive radar dashboard."""
    db = Database()
    stats = db.get_stats()
    leads = db.get_leads(limit=50)
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={
            "stats": stats,
            "leads": leads,
        },
    )


@app.get("/api/leads")
async def api_leads(
    region: str = Query("all", description="europe_uk, gcc_mena, global, all"),
    tier: str = Query("all", description="Tier-A, Tier-B, Tier-C, all"),
    high_yield_only: bool = Query(False, description="Filter daily_rate >= 700 EUR"),
    min_rate: float | None = Query(None, description="Minimum daily rate in EUR"),
    persona: str = Query("all", description="Target persona name or all"),
    q: str | None = Query(None, description="Search term in title, company, description"),
    limit: int = Query(50, ge=1, le=200),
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
        search_query=q,
        limit=limit,
        offset=offset,
    )
    return {"leads": leads, "count": len(leads)}


@app.get("/api/lead/{posting_id}")
async def api_lead_detail(posting_id: str):
    """API endpoint for single opportunity dossier."""
    db = Database()
    lead = db.get_lead(posting_id)
    if not lead:
        raise HTTPException(status_code=404, detail="Lead not found")
    return lead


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
