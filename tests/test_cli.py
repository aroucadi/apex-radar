"""Tests for CLI options, parsing, and commands."""

import re
from unittest.mock import MagicMock, patch
from typer.testing import CliRunner
from src.cli import app
from src.models.evaluation import SyncRunReport
from datetime import datetime, timezone

runner = CliRunner()


def strip_ansi(text: str) -> str:
    """Strip ANSI escape sequences from rich/typer CLI output."""
    return re.sub(r"\x1b\[[0-9;]*[a-zA-Z]", "", text)


def test_cli_help():
    """Verify top-level help exits cleanly."""
    res = runner.invoke(app, ["--help"])
    assert res.exit_code == 0
    assert "Apex Radar" in strip_ansi(res.output)


def test_scan_options_support_dry_run_and_no_dry_run():
    """Verify scan command supports both --dry-run and --no-dry-run flags without Typer option errors."""
    help_res = runner.invoke(app, ["scan", "--help"])
    assert help_res.exit_code == 0
    clean_out = strip_ansi(help_res.output)
    assert "--dry-run" in clean_out
    assert "--no-dry-run" in clean_out

    # Mock orchestrator to verify dry_run parameter passing
    with patch("src.cli.RadarOrchestrator") as mock_orch_cls:
        mock_instance = MagicMock()
        mock_instance.run_sync.return_value = SyncRunReport(
            run_id="test_run",
            started_at=datetime.now(timezone.utc),
            status="success",
        )
        mock_orch_cls.return_value = mock_instance

        # Test --no-dry-run flag
        res_no_dry = runner.invoke(app, ["scan", "--no-dry-run"])
        assert res_no_dry.exit_code == 0
        mock_instance.run_sync.assert_called_with(dry_run=False, region_filter=None)

        # Test --dry-run flag
        res_dry = runner.invoke(app, ["scan", "--dry-run"])
        assert res_dry.exit_code == 0
        mock_instance.run_sync.assert_called_with(dry_run=True, region_filter=None)


def test_schedule_options_support_dry_run_and_no_dry_run():
    """Verify schedule command help contains flag pair."""
    help_res = runner.invoke(app, ["schedule", "--help"])
    assert help_res.exit_code == 0
    clean_out = strip_ansi(help_res.output)
    assert "--dry-run" in clean_out
    assert "--no-dry-run" in clean_out
