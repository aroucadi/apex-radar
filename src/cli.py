"""Rich CLI interface for Remote AI Contract Radar."""

import sys
from pathlib import Path

# Ensure project root is on sys.path
BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from datetime import datetime, timezone
import typer
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from src.alerts.telegram import TelegramDispatcher
from src.config import settings
from src.models.evaluation import MatchEvaluation
from src.models.lead import Compensation, ContractLead
from src.pipeline.orchestrator import RadarOrchestrator
from src.storage.database import Database

app = typer.Typer(
    name="radar",
    help="Remote AI Contract Radar: High-Ticket Contract Opportunity Engine for Europe, MENA & Global Tech.",
    add_completion=False,
)
console = Console()


@app.command()
def scan(
    dry_run: bool = typer.Option(False, "--dry-run/--no-dry-run", help="Simulate alerts without sending to Telegram"),
    region: str = typer.Option("all", "--region", help="Filter connectors: all, europe_uk, gcc_mena, global_remote"),
):
    """Run full radar scan across Europe/UK, GCC/MENA, and Global tech feeds."""
    console.print(Panel.fit("[bold cyan]Remote AI Contract Radar[/bold cyan] - Starting Multi-Region Ingestion & Evaluation", border_style="cyan"))

    orchestrator = RadarOrchestrator()
    region_arg = None if region == "all" else region

    with console.status("[bold green]Scanning feeds, filtering contract/remote gates, and scoring leads...[/bold green]"):
        report = orchestrator.run_sync(dry_run=dry_run, region_filter=region_arg)

    table = Table(title=f"Sync Run Summary: {report.run_id}", border_style="green")
    table.add_column("Metric", style="bold cyan")
    table.add_column("Count", justify="right")

    table.add_row("Raw Postings Ingested", str(report.raw_fetched))
    table.add_row("Passed Gating (Remote + Contract)", str(report.gated_passed))
    table.add_row("Deduplicated / Reposts Filtered", str(report.deduplicated))
    table.add_row("Tier-A Opportunities (Score >= 85)", f"[bold green]{report.tier_a_count}[/bold green]")
    table.add_row("Tier-B Opportunities (Score 70-84)", f"[yellow]{report.tier_b_count}[/yellow]")
    table.add_row("Telegram Alerts Dispatched", f"[bold magenta]{report.alerts_sent}[/bold magenta]")
    table.add_row("Status", f"[bold]{report.status.upper()}[/bold]")

    console.print(table)


@app.command(name="list")
def list_leads(
    tier: str = typer.Option("all", "--tier", help="Filter by tier: all, Tier-A, Tier-B, Tier-C"),
    region: str = typer.Option("all", "--region", help="Filter by region: all, europe_uk, gcc_mena, global"),
    high_yield_only: bool = typer.Option(False, "--high-yield", help="Show only contracts >= €700/day"),
    limit: int = typer.Option(25, "--limit", help="Max records to display"),
):
    """List scored contract leads with rate badges and persona tags."""
    db = Database()
    leads = db.get_leads(
        tier=None if tier == "all" else tier,
        region=None if region == "all" else region,
        is_high_yield=True if high_yield_only else None,
        limit=limit,
    )

    if not leads:
        console.print("[yellow]Zero contract leads match your current criteria. Run 'apex-radar sync' to ingest fresh postings.[/yellow]")
        return

    table = Table(title="Scored Remote Contract Opportunities", border_style="cyan")
    table.add_column("Score", justify="center", style="bold")
    table.add_column("Tier", justify="center")
    table.add_column("Title", style="bold white")
    table.add_column("Company", style="dim")
    table.add_column("Region", justify="center")
    table.add_column("Daily Rate (EUR)", justify="right")
    table.add_column("Yield", justify="center")
    table.add_column("URL", style="blue")

    for l in leads:
        score = l.get("fit_score", 0)
        score_style = "bold green" if score >= 85 else ("yellow" if score >= 70 else "white")
        tier_label = l.get("tier", "N/A")

        rate_val = l.get("daily_rate_eur")
        rate_display = f"€{rate_val:.0f}" if rate_val else "[dim]Not Stated[/dim]"

        yield_badge = "[bold yellow]💎 ≥€700[/bold yellow]" if l.get("is_high_yield") else "[dim]Standard[/dim]"

        region_code = {
            "europe_uk": "🇪🇺 Europe/UK",
            "gcc_mena": "🇦🇪 GCC/MENA",
            "global": "🌐 Global",
        }.get(l.get("region"), l.get("region"))

        table.add_row(
            f"[{score_style}]{score}[/{score_style}]",
            tier_label,
            l.get("title", "")[:42],
            l.get("company", "")[:24],
            region_code,
            rate_display,
            yield_badge,
            l.get("url", "")[:35] + "...",
        )

    console.print(table)


@app.command()
def show(posting_id: str):
    """Show detailed opportunity dossier including matched strengths and outreach hook."""
    db = Database()
    lead = db.get_lead(posting_id)
    if not lead:
        console.print(f"[red]Zero leads match ID: {posting_id}[/red]")
        return

    rate_eur = lead.get("daily_rate_eur")
    rate_eur_str = f"€{rate_eur:.0f}/day" if rate_eur else "Negotiable"

    console.print(Panel(
        f"[bold white]{lead['title']}[/bold white]\n"
        f"[dim]{lead['company']} | {lead['region'].upper()} | 100% Remote ({lead['remote_scope']})[/dim]\n\n"
        f"[bold cyan]Compensation:[/bold cyan] {lead['original_rate_str'] or 'Not Disclosed'} (EUR Equivalent: {rate_eur_str})\n"
        f"[bold cyan]Yield Status:[/bold cyan] {'💎 HIGH YIELD (≥€700/day)' if lead.get('is_high_yield') else 'Standard'}\n"
        f"[bold cyan]Fit Score:[/bold cyan] {lead.get('fit_score', 0)}/100 ({lead.get('tier', 'Tier-C')})\n"
        f"[bold cyan]Target Persona:[/bold cyan] {lead.get('target_persona', 'N/A')}\n\n"
        f"[bold green]Matched Strengths:[/bold green]\n"
        + "\n".join(f"  • {s}" for s in lead.get('matched_strengths', [])) + "\n\n"
        f"[bold yellow]Suggested Executive Outreach Hook:[/bold yellow]\n"
        f"\"{lead.get('outreach_hook', 'N/A')}\"\n\n"
        f"[bold blue]Direct Link:[/bold blue] {lead['url']}",
        title=f"Opportunity Dossier [{posting_id[:12]}]",
        border_style="cyan"
    ))


@app.command()
def stats():
    """Display overall pipeline health, radar metrics, and telemetry."""
    db = Database()
    st = db.get_stats()

    table = Table(title="Remote AI Contract Radar - Portfolio Telemetry", border_style="cyan")
    table.add_column("Category", style="bold cyan")
    table.add_column("Metric", style="bold white")

    table.add_row("Total Active Contracts", str(st["total_active_contracts"]))
    table.add_row("High-Yield Contracts (≥ €700/day)", f"[bold yellow]{st['high_yield_contracts']}[/bold yellow]")
    table.add_row("Tier-A Opportunities (Score ≥ 85)", f"[bold green]{st['tier_a_opportunities']}[/bold green]")
    table.add_row("Tier-B Opportunities (Score 70-84)", f"[yellow]{st['tier_b_opportunities']}[/yellow]")
    table.add_row("Average Disclosed Day Rate", f"€{st['avg_daily_rate_eur']:.0f}/day" if st['avg_daily_rate_eur'] else "N/A")
    table.add_row("🇨🇭 Switzerland (P0) Pipeline Count", f"[bold cyan]{st.get('switzerland_count', 0)}[/bold cyan]")
    table.add_row("Europe & UK Pipeline Count", str(st["europe_uk_count"]))
    table.add_row("GCC & MENA Pipeline Count", str(st["gcc_mena_count"]))
    table.add_row("Global Remote Pipeline Count", str(st["global_count"]))
    table.add_row("Telegram Push Alerts Dispatched", f"[bold magenta]{st['alerts_dispatched']}[/bold magenta]")

    console.print(table)


@app.command()
def test_alert():
    """Dispatch a test alert to your configured Telegram channel to verify connectivity."""
    dispatcher = TelegramDispatcher()
    console.print(f"Testing Telegram Alert to Chat ID: [bold]{dispatcher.chat_id or 'Not Configured'}[/bold]")

    test_lead = ContractLead(
        posting_id="test_lead_verify",
        source_platform="cli_test",
        external_id="test_1",
        title="Principal AI Delivery Lead (Agentic SDLC & MCP)",
        company="Global FinTech Lab",
        region="europe_uk",
        is_remote=True,
        remote_scope="emea",
        is_contract=True,
        contract_type="contract",
        compensation=Compensation(
            raw_str="€900 / day",
            currency="EUR",
            min_amount=900,
            max_amount=900,
            daily_rate_eur=900.0,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=0,
        url="https://example.com/test-alert",
        full_description="Test opportunity alert for Alaa Eddine Roucadi.",
    )

    test_eval = MatchEvaluation(
        evaluation_id="eval_test_1",
        posting_id="test_lead_verify",
        fit_score=94,
        tier="Tier-A",
        target_persona="AI-Augmented SDLC Architect",
        matched_strengths=["Model Context Protocol (MCP)", "Jira Agentic Workflows", "Tier-1 Banking LeSS"],
        concerns_or_gaps=[],
        outreach_hook="Noticed you are scaling agentic SDLC workflows. Having deployed MCP integrations cutting Jira refinement by 40% in enterprise banking, I'd love to connect.",
        evaluator_model="cli-test",
    )

    alert_result = dispatcher.dispatch(test_lead, test_eval, dry_run=False)
    if alert_result.status == "sent":
        console.print("[bold green]Success![/bold green] Telegram alert successfully delivered to your channel.")
    else:
        console.print(f"[yellow]Alert dispatch status: {alert_result.status}.[/yellow] (If credentials are not yet set in .env, this is expected in dry-run/local mode).")


@app.command()
def serve(
    host: str = typer.Option("127.0.0.1", "--host", help="Host interface to bind"),
    port: int = typer.Option(8000, "--port", help="Port to listen on"),
):
    """Launch the interactive web radar dashboard."""
    import uvicorn
    console.print(f"[bold green]Starting Web Radar Dashboard at http://{host}:{port}[/bold green]")
    uvicorn.run("src.ui.app:app", host=host, port=port, reload=False)


@app.command()
def schedule(
    interval_hours: int = typer.Option(4, "--interval-hours", help="Sync interval in hours"),
    dry_run: bool = typer.Option(False, "--dry-run/--no-dry-run", help="Simulate alerts without sending"),
):
    """Run continuous scheduled radar sync loop in background."""
    import time
    console.print(f"[bold green]Starting Radar Autonomous Daemon[/bold green] (Interval: every {interval_hours} hours)")
    orchestrator = RadarOrchestrator()

    try:
        while True:
            console.print(f"\n[cyan][{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] Triggering scheduled sync...[/cyan]")
            report = orchestrator.run_sync(dry_run=dry_run)
            console.print(f"[green]✓ Sync complete: {report.gated_passed} gated, {report.tier_a_count} Tier-A alerts dispatched.[/green]")
            console.print(f"[dim]Sleeping for {interval_hours} hours. Press Ctrl+C to terminate.[/dim]")
            time.sleep(interval_hours * 3600)
    except KeyboardInterrupt:
        console.print("\n[yellow]Radar daemon stopped by user.[/yellow]")


if __name__ == "__main__":
    app()
