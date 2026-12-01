"""Unit tests for Universal Public ATS Connector (Greenhouse, Lever, Ashby)."""

import json
from unittest.mock import MagicMock

from src.connectors.universal_ats import UniversalATSConnector


def test_universal_ats_greenhouse_parsing():
    """Verify Greenhouse public JSON API parsing into RawPosting."""
    connector = UniversalATSConnector()
    mock_gh_response = {
        "jobs": [
            {
                "id": 101,
                "title": "Lead Cloud Infrastructure Architect (Contract)",
                "location": {"name": "Remote EMEA"},
                "content": "<p>6-month contracting engagement leading Azure cloud migration.</p>",
                "absolute_url": "https://boards.greenhouse.io/gitlab/jobs/101",
            }
        ]
    }

    connector.fetch_url = MagicMock(return_value=json.dumps(mock_gh_response))

    postings = connector._fetch_greenhouse("gitlab")
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Lead Cloud Infrastructure Architect (Contract)"
    assert p.company == "Gitlab"
    assert p.location_raw == "Remote EMEA"
    assert "Azure cloud migration" in p.full_text
    assert p.raw_url == "https://boards.greenhouse.io/gitlab/jobs/101"
    assert p.raw_id == "gh_gitlab_101"


def test_universal_ats_lever_parsing():
    """Verify Lever public JSON API parsing into RawPosting."""
    connector = UniversalATSConnector()
    mock_lever_response = [
        {
            "id": "lev_999",
            "text": "Senior GenAI Solutions Engineer",
            "categories": {"location": "London / Remote"},
            "workplaceType": "remote",
            "descriptionPlain": "Outside IR35 contract delivery across banking microservices.",
            "hostedUrl": "https://jobs.lever.co/kinsta/lev_999",
        }
    ]

    connector.fetch_url = MagicMock(return_value=json.dumps(mock_lever_response))

    postings = connector._fetch_lever("kinsta")
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Senior GenAI Solutions Engineer"
    assert p.company == "Kinsta"
    assert p.location_raw == "London / Remote"
    assert "Outside IR35 contract delivery" in p.full_text
    assert p.raw_url == "https://jobs.lever.co/kinsta/lev_999"
    assert p.raw_id == "lev_kinsta_lev_999"


def test_universal_ats_ashby_parsing():
    """Verify Ashby public JSON API parsing into RawPosting."""
    connector = UniversalATSConnector()
    mock_ashby_response = {
        "jobs": [
            {
                "id": "ash_555",
                "title": "Interim Head of Engineering",
                "location": "Worldwide Remote",
                "compensation": {"compensationSummary": "$150,000 - $180,000 / year or $800 / day"},
                "descriptionHtml": "<p>Fractional / Interim technical leadership.</p>",
                "jobUrl": "https://jobs.ashbyhq.com/linear/ash_555",
            }
        ]
    }

    connector.fetch_url = MagicMock(return_value=json.dumps(mock_ashby_response))

    postings = connector._fetch_ashby("linear")
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Interim Head of Engineering"
    assert p.company == "Linear"
    assert p.location_raw == "Worldwide Remote"
    assert "$800 / day" in p.full_text
    assert p.raw_url == "https://jobs.ashbyhq.com/linear/ash_555"
    assert p.raw_id == "ash_linear_ash_555"


def test_universal_ats_dynamic_registration():
    """Verify dynamic runtime registration of new enterprise boards."""
    connector = UniversalATSConnector()
    connector.add_company_board("greenhouse", "spotify")
    assert "spotify" in connector.boards["greenhouse"]

    connector.add_company_board("ashby", "openai")
    assert "openai" in connector.boards["ashby"]

    connector.add_company_board("workable", "revolut")
    assert "revolut" in connector.boards["workable"]
