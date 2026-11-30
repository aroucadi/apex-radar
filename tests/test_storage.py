"""Tests for SQLite persistence layer."""

import tempfile
from datetime import datetime, timezone
from pathlib import Path

import pytest

from src.models.lead import Compensation, ContractLead
from src.models.evaluation import MatchEvaluation, TelegramAlert
from src.storage.database import Database


@pytest.fixture
def temp_db():
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = Path(f.name)
    db = Database(db_path=db_path)
    yield db
    if db_path.exists():
        try:
            db_path.unlink()
        except Exception:
            pass


def test_save_and_retrieve_lead(temp_db):
    lead = ContractLead(
        posting_id="hash_test_123",
        source_platform="jobserve_uk",
        external_id="ext_999",
        title="Lead AI Delivery Architect",
        company="Fintech London Ltd",
        region="europe_uk",
        is_remote=True,
        remote_scope="emea",
        is_contract=True,
        contract_type="contract",
        compensation=Compensation(
            raw_str="£800 / day",
            currency="GBP",
            min_amount=800,
            max_amount=800,
            period="day",
            daily_rate_eur=936.0,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=1,
        url="https://example.com/job/999",
        full_description="Leading GenAI delivery squads across core banking microservices...",
        skills_detected=["mcp", "jira", "less"],
    )

    is_new = temp_db.save_lead(lead)
    assert is_new is True
    assert temp_db.lead_exists("hash_test_123") is True
    assert temp_db.lead_exists("non_existent_id") is False

    # Re-saving should update, not insert duplicate
    is_new_again = temp_db.save_lead(lead)
    assert is_new_again is False

    retrieved = temp_db.get_lead("hash_test_123")
    assert retrieved is not None
    assert retrieved["title"] == "Lead AI Delivery Architect"
    assert retrieved["daily_rate_eur"] == 936.0
    assert retrieved["is_high_yield"] == 1
    assert "mcp" in retrieved["skills_detected"]


def test_save_evaluation_and_query_filter(temp_db):
    lead = ContractLead(
        posting_id="lead_abc",
        source_platform="free_work",
        external_id="fw_1",
        title="Coach Agile & Transformation IA",
        company="Banque Paris",
        region="europe_uk",
        is_remote=True,
        remote_scope="europe",
        is_contract=True,
        contract_type="freelance",
        compensation=Compensation(
            raw_str="850 € / jour",
            currency="EUR",
            min_amount=850,
            max_amount=850,
            period="day",
            daily_rate_eur=850.0,
            is_high_yield=True,
        ),
        published_date=datetime.now(timezone.utc),
        age_days=0,
        url="https://example.com/fw1",
        full_description="Accompagnement des squads vers l'agilité et l'IA générative...",
    )
    temp_db.save_lead(lead)

    eval_record = MatchEvaluation(
        evaluation_id="eval_1",
        posting_id="lead_abc",
        fit_score=92,
        tier="Tier-A",
        target_persona="AI Delivery Lead",
        matched_strengths=["Banking LeSS", "GenAI workflows"],
        concerns_or_gaps=[],
        outreach_hook="Noticed you are scaling AI squads in banking...",
        evaluator_model="test-model",
    )
    temp_db.save_evaluation(eval_record)

    leads = temp_db.get_leads(tier="Tier-A", is_high_yield=True)
    assert len(leads) == 1
    assert leads[0]["fit_score"] == 92
    assert leads[0]["tier"] == "Tier-A"
    assert leads[0]["outreach_hook"] == "Noticed you are scaling AI squads in banking..."


def test_alert_tracking(temp_db):
    lead = ContractLead(
        posting_id="post_999",
        source_platform="himalayas",
        external_id="h_999",
        title="AI Delivery Lead",
        company="Global AI Corp",
        region="global",
        is_remote=True,
        remote_scope="worldwide",
        is_contract=True,
        contract_type="contract",
        published_date=datetime.now(timezone.utc),
        age_days=0,
        url="https://example.com/h999",
        full_description="Leading global AI teams remotely...",
    )
    temp_db.save_lead(lead)

    assert temp_db.is_alerted("post_999") is False

    alert = TelegramAlert(
        alert_id="alt_1",
        posting_id="post_999",
        channel="telegram",
        status="sent",
        message_payload="Test alert message",
    )
    temp_db.record_alert(alert)

    assert temp_db.is_alerted("post_999") is True


def test_telemetry_events_storage(temp_db):
    event_id1 = temp_db.record_telemetry_event(
        event_name="onboarding_started",
        user_id="contractor_42",
        properties={"step": "gateway", "browser": "headless"},
    )
    assert event_id1 is not None
    assert event_id1 > 0

    event_id2 = temp_db.record_telemetry_event(
        event_name="aha_moment_reached",
        user_id="contractor_42",
        properties={"action": "pitch_copied", "elapsed_ms": 18400},
    )
    assert event_id2 > event_id1

    # Query all events
    events = temp_db.get_telemetry_events(user_id="contractor_42")
    assert len(events) == 2
    assert events[0]["event_name"] == "aha_moment_reached"
    assert events[0]["properties"]["action"] == "pitch_copied"
    assert events[1]["event_name"] == "onboarding_started"

    # Query filtered by event_name
    aha_events = temp_db.get_telemetry_events(event_name="aha_moment_reached")
    assert len(aha_events) >= 1
    assert aha_events[0]["user_id"] == "contractor_42"

    # Query cohort window
    cohort = temp_db.get_cohort_telemetry(event_name="aha_moment_reached", since_days=1)
    assert len(cohort) >= 1
    assert cohort[0]["event_name"] == "aha_moment_reached"
