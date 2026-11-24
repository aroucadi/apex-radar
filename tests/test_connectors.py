"""Unit tests for connectors."""

import json
from src.connectors.europe_uk import EuropeUKConnector
from src.connectors.gcc_mena import GCCMenaConnector
from src.connectors.global_remote import GlobalRemoteConnector


SAMPLE_RSS = """<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:dc="http://purl.org/dc/elements/1.1/">
    <channel>
        <title>Tech IT Jobs</title>
        <item>
            <title>Lead Delivery Coach / AI SDLC (Freelance 100% Remote)</title>
            <link>https://example.com/jobs/12345</link>
            <description><![CDATA[<p>Mission freelance de 6 mois renouvelable. TJM 800 - 950 €. Profil Senior Agile / AI tooling.</p>]]></description>
            <dc:creator>Fintech Innovators</dc:creator>
            <guid>https://example.com/jobs/12345</guid>
        </item>
    </channel>
</rss>
"""

SAMPLE_JOBICY_JSON = {
    "jobs": [
        {
            "id": 99881,
            "jobTitle": "Principal AI Delivery Lead (Contract)",
            "companyName": "AI Agents Labs",
            "url": "https://jobicy.com/jobs/99881",
            "jobGeo": "EMEA / Worldwide",
            "jobType": "contract",
            "jobDescription": "<p>We are seeking a seasoned Delivery Lead to architect AI-assisted development workflows.</p>",
        }
    ]
}

SAMPLE_REMOTIVE_JSON = {
    "jobs": [
        {
            "id": 77665,
            "title": "Fractional Agile Coach & AI Transformation",
            "company_name": "Scaleup Global",
            "url": "https://remotive.com/jobs/77665",
            "candidate_required_location": "Worldwide",
            "job_type": "contract",
            "salary": "$900/day or B2B equivalent",
            "description": "Lead cross-functional engineering tribes implementing GenAI workflows.",
        }
    ]
}


def test_europe_uk_rss_parsing():
    connector = EuropeUKConnector()
    postings = connector._parse_rss(SAMPLE_RSS, "free_work_test")
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Lead Delivery Coach / AI SDLC (Freelance 100% Remote)"
    assert p.company == "Fintech Innovators"
    assert "TJM 800 - 950 €" in p.full_text
    assert p.source_platform == "free_work_test"


def test_gcc_mena_rss_parsing():
    connector = GCCMenaConnector()
    postings = connector._parse_rss(SAMPLE_RSS, "bayt_test")
    assert len(postings) == 1
    p = postings[0]
    assert "AI SDLC" in p.title
    assert p.location_raw == "GCC / MENA Remote"


def test_global_remote_jobicy_parsing():
    connector = GlobalRemoteConnector()
    postings = connector._parse_jobicy(SAMPLE_JOBICY_JSON)
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Principal AI Delivery Lead (Contract)"
    assert p.company == "AI Agents Labs"
    assert p.location_raw == "EMEA / Worldwide"
    assert "jobicy_" in p.raw_id


def test_global_remote_remotive_parsing():
    connector = GlobalRemoteConnector()
    postings = connector._parse_remotive(SAMPLE_REMOTIVE_JSON)
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Fractional Agile Coach & AI Transformation"
    assert p.company == "Scaleup Global"
    assert "$900/day" in p.full_text
