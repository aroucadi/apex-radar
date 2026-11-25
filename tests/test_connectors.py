"""Unit tests for connectors."""

import json
from src.connectors.switzerland_dach import SwitzerlandDACHConnector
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

SAMPLE_SWISSDEV_JSON = [
    {
        "_id": "ch_job_001",
        "jobUrl": "lead-delivery-architect-zurich",
        "name": "Lead Delivery Architect / AI SDLC",
        "company": "Swiss Private Bank",
        "actualCity": "Zurich",
        "cityCategory": "Zurich",
        "workplace": "remote",
        "annualSalaryFrom": 130,
        "annualSalaryTo": 160,
        "technologies": ["Jira", "AWS", "Python", "GenAI"],
    }
]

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

SAMPLE_JOBICY_UK_JSON = {
    "jobs": [
        {
            "id": 99882,
            "jobTitle": "Enterprise Agile Coach & Delivery Lead (Outside IR35)",
            "companyName": "London FinTech Scaleup",
            "url": "https://jobicy.com/jobs/99882",
            "jobGeo": "UK",
            "jobType": "contract",
            "jobDescription": "<p>Rate: £750 - £850/day Outside IR35. Lead delivery flow across 4 squads.</p>",
        }
    ]
}

SAMPLE_JOBICY_UAE_JSON = {
    "jobs": [
        {
            "id": 99883,
            "jobTitle": "Head of AI Delivery & Operating Model",
            "companyName": "Dubai Digital Authority",
            "url": "https://jobicy.com/jobs/99883",
            "jobGeo": "United Arab Emirates",
            "jobType": "contract",
            "jobDescription": "<p>High-yield advisory mandate in Dubai. Day rate: 4,000 AED / day.</p>",
        }
    ]
}

SAMPLE_REMOTEOK_JSON = [
    {"legal": "terms"},
    {
        "id": "rok_101",
        "position": "Fractional Head of Delivery (AI Systems)",
        "company": "DeepTech Autonomous",
        "url": "https://remoteok.com/jobs/rok_101",
        "location": "Worldwide",
        "tags": ["ai", "management", "contract"],
        "salary_min": 140000,
        "salary_max": 180000,
        "description": "Lead multi-agent systems deployment and agile delivery telemetry.",
    },
]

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


def test_switzerland_swissdevjobs_parsing():
    connector = SwitzerlandDACHConnector()
    postings = connector._parse_swissdevjobs(SAMPLE_SWISSDEV_JSON)
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Lead Delivery Architect / AI SDLC"
    assert p.company == "Swiss Private Bank"
    assert "Switzerland - Zurich" in p.location_raw
    assert "CHF 130'000" in p.full_text
    assert "swissdev_" in p.raw_id


def test_switzerland_jobicy_parsing():
    connector = SwitzerlandDACHConnector()
    postings = connector._parse_jobicy(SAMPLE_JOBICY_JSON)
    assert len(postings) == 1
    p = postings[0]
    assert p.location_raw == "Switzerland / Remote"
    assert p.source_platform == "jobicy_switzerland"


def test_europe_uk_rss_parsing():
    connector = EuropeUKConnector()
    postings = connector._parse_rss(SAMPLE_RSS, "free_work_freelance")
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Lead Delivery Coach / AI SDLC (Freelance 100% Remote)"
    assert p.company == "Fintech Innovators"
    assert "TJM 800 - 950 €" in p.full_text
    assert p.source_platform == "free_work_freelance"


def test_europe_uk_jobicy_parsing():
    connector = EuropeUKConnector()
    postings = connector._parse_jobicy(SAMPLE_JOBICY_UK_JSON, "jobicy_uk")
    assert len(postings) == 1
    p = postings[0]
    assert "Outside IR35" in p.title
    assert p.company == "London FinTech Scaleup"
    assert p.source_platform == "jobicy_uk"


def test_gcc_mena_rss_parsing():
    connector = GCCMenaConnector()
    postings = connector._parse_rss(SAMPLE_RSS, "wwr_product_emea")
    assert len(postings) == 1
    p = postings[0]
    assert "AI SDLC" in p.title
    assert p.location_raw == "GCC / MENA Remote"


def test_gcc_mena_jobicy_parsing():
    connector = GCCMenaConnector()
    postings = connector._parse_jobicy(SAMPLE_JOBICY_UAE_JSON, "jobicy_uae")
    assert len(postings) == 1
    p = postings[0]
    assert "Dubai Digital Authority" in p.company
    assert p.source_platform == "jobicy_uae"


def test_global_remote_jobicy_parsing():
    connector = GlobalRemoteConnector()
    postings = connector._parse_jobicy(SAMPLE_JOBICY_JSON)
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Principal AI Delivery Lead (Contract)"
    assert p.company == "AI Agents Labs"
    assert p.location_raw == "EMEA / Worldwide"
    assert "jobicy_" in p.raw_id


def test_global_remote_remoteok_parsing():
    connector = GlobalRemoteConnector()
    postings = connector._parse_remoteok(SAMPLE_REMOTEOK_JSON)
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Fractional Head of Delivery (AI Systems)"
    assert p.company == "DeepTech Autonomous"
    assert "remoteok_" in p.raw_id


def test_global_remote_remotive_parsing():
    connector = GlobalRemoteConnector()
    postings = connector._parse_remotive(SAMPLE_REMOTIVE_JSON)
    assert len(postings) == 1
    p = postings[0]
    assert p.title == "Fractional Agile Coach & AI Transformation"
    assert p.company == "Scaleup Global"
    assert "$900/day" in p.full_text
