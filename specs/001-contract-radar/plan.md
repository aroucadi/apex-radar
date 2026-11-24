# Implementation Plan: Remote AI Contract Radar

**Feature Branch**: `001-contract-radar`  
**Specification**: `specs/001-contract-radar/spec.md`  
**Data Model**: `specs/001-contract-radar/data-model.md`  
**Status**: Approved  

---

## 1. System Architecture

```
[Connectors: Europe/UK, GCC/MENA, Global Remote]
                      │
                      ▼
             [Raw Lead Ingestion]
                      │
                      ▼
         [Hard Gating: Remote & Contract]
                      │
                      ▼
           [SHA-256 Deduplication]
                      │
                      ▼
          [Compensation Normalizer] (EUR Daily Rate Equivalent)
                      │
                      ▼
      [Semantic Evaluator: Gemini Flash / Rule Fallback]
       (Score 0-100, Tier A/B/C, 2-Sentence Pitch Hook)
                      │
            ┌─────────┴─────────┐
            ▼                   ▼
    [Tier-A Leads]      [All Leads: Tier A/B/C]
            │                   │
            ▼                   ▼
  [Telegram Alert Bot]   [SQLite Store & Web Radar UI]
```

---

## 2. Directory Structure

```text
D:\rouca\DVM\workPlace\remote-ai-contract-radar/
├── .specify/                   # Spec Kit infrastructure
├── specs/                      # Living specifications
│   └── 001-contract-radar/
│       ├── spec.md
│       ├── data-model.md
│       ├── plan.md
│       └── tasks.md
├── src/
│   ├── __init__.py
│   ├── config.py               # Settings, API keys, thresholds
│   ├── models/                 # Pydantic domain models
│   │   ├── __init__.py
│   │   ├── lead.py
│   │   └── evaluation.py
│   ├── connectors/             # Modular job board connectors
│   │   ├── __init__.py
│   │   ├── base.py             # Abstract Connector class
│   │   ├── europe_uk.py        # Free-Work, JobServe, Freelancermap
│   │   ├── gcc_mena.py         # Bayt, GulfTalent, regional remote feeds
│   │   └── global_remote.py    # Himalayas, Jobicy, Remotive, WeWorkRemotely
│   ├── pipeline/               # Core processing engine
│   │   ├── __init__.py
│   │   ├── gater.py            # Strict Contract & Remote filters
│   │   ├── deduplicator.py     # SHA-256 fingerprinting
│   │   ├── normalizer.py       # Currency & Day-rate normalizer
│   │   └── orchestrator.py     # End-to-end sync workflow
│   ├── evaluator/              # AI Matching & Pitch Hook Generator
│   │   ├── __init__.py
│   │   ├── candidate_profile.py # Alaa Eddine Roucadi CV definition
│   │   ├── gemini_evaluator.py # LLM scoring via google-genai
│   │   └── rule_fallback.py    # Deterministic offline scoring
│   ├── alerts/                 # Dispatchers
│   │   ├── __init__.py
│   │   └── telegram.py         # Formatted Telegram alert dispatcher
│   ├── storage/                # SQLite persistence
│   │   ├── __init__.py
│   │   └── database.py         # SQLite CRUD & migrations
│   ├── ui/                     # Interactive Web Radar
│   │   ├── __init__.py
│   │   ├── app.py              # FastAPI web server
│   │   └── templates/
│   │       └── index.html      # Anti-slop Obsidian/Phosphor UI
│   └── cli.py                  # Rich terminal CLI commands
├── tests/                      # Comprehensive test suite
│   ├── conftest.py
│   ├── test_gater.py
│   ├── test_normalizer.py
│   ├── test_deduplicator.py
│   ├── test_evaluator.py
│   ├── test_connectors.py
│   └── test_storage.py
├── data/                       # Local SQLite DB & raw cache (gitignored)
├── requirements.txt
├── README.md
└── .env.example
```

---

## 3. Technology Stack & Key Dependencies

- **Language & Runtime**: Python 3.13 (`py`)
- **Validation**: Pydantic v2
- **Networking**: `httpx` (async HTTP client with timeouts, retry handling, and user-agent rotation)
- **AI / LLM**: `google-genai` (Official Google GenAI SDK for Gemini 1.5 Flash evaluation)
- **Database**: SQLite3 with standard library + WAL mode for concurrency
- **CLI & Output**: `rich` & `typer`
- **Web Dashboard**: `fastapi` & `uvicorn` with self-contained HTML/Tailwind/Vanilla JS
- **Testing**: `pytest`, `pytest-asyncio`

---

## 4. Phased Implementation Roadmap

1. **Phase 1: Foundation & Data Model**
   - Core Pydantic models (`lead.py`, `evaluation.py`).
   - SQLite database schema & migrations (`storage/database.py`).
   - Configuration management (`config.py`).
2. **Phase 2: Ingestion & Modular Connectors**
   - Base connector with retry, pacing, caching.
   - Europe/UK connector (JobServe, Free-Work RSS/APIs).
   - GCC/MENA connector (Bayt/Gulf feeds).
   - Global Remote connector (Himalayas, Jobicy, Remotive APIs).
3. **Phase 3: Gating, Normalization & Deduplication**
   - Strict Contract Gate (positive freelance signals, negative permanent blocks).
   - Strict Remote Gate (100% remote / EMEA timezone match).
   - Currency & Daily Rate Normalization (identifying $\ge €700$/day high-yield).
   - SHA-256 fingerprinting & 30-day staleness quarantine.
4. **Phase 4: Semantic Evaluator & CV Calibration**
   - Candidate CV profile definition (Alaa Eddine Roucadi).
   - Gemini 1.5 Flash semantic scorer + prompt engineering.
   - Deterministic rule-based fallback when offline or no API key.
   - 2-sentence executive outreach hook generator.
5. **Phase 5: Telegram Push Alert Dispatcher**
   - Formatted Markdown Telegram alerts for Tier-A leads.
   - Alert history tracking to guarantee zero duplicates.
6. **Phase 6: Visual Web Dashboard & CLI Interface**
   - Fast, aesthetic web interface (Obsidian/Phosphor theme, Syne font, high-yield badge filter, search, persona tags).
   - CLI commands (`radar scan`, `radar list`, `radar stats`, `radar test-alert`).
7. **Phase 7: End-to-End Verification & Real-World Execution**
   - Unit tests covering all components.
   - Live integration scan.
   - Documentation & verification report.
