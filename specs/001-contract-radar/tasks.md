# Task Breakdown: Remote AI Contract Radar Engine

**Feature Branch**: `001-contract-radar`  
**Specification**: `specs/001-contract-radar/spec.md`  
**Plan**: `specs/001-contract-radar/plan.md`  
**Status**: Completed  

---

## Task Checklist & Execution Progress

### Phase 1: Foundation & Data Layer
- [x] **T001**: Set up project root files: `.gitignore`, `requirements.txt`, `.env.example`, `README.md`.
- [x] **T002**: Implement configuration module `src/config.py` with environment variable loading.
- [x] **T003**: Implement Pydantic domain models in `src/models/lead.py` and `src/models/evaluation.py`.
- [x] **T004**: Implement SQLite storage layer in `src/storage/database.py` with schema creation and CRUD operations.
- [x] **T005**: Write unit tests for storage layer in `tests/test_storage.py` and verify.

### Phase 2: Ingestion & Multi-Regional Connectors
- [x] **T006**: Implement abstract base connector `src/connectors/base.py` with HTTP client, retries, and caching.
- [x] **T007**: Implement Europe & UK connector `src/connectors/europe_uk.py` (Free-Work, JobServe, Freelancermap feeds).
- [x] **T008**: Implement GCC & MENA connector `src/connectors/gcc_mena.py` (Bayt, GulfTalent remote contracts).
- [x] **T009**: Implement Global Remote connector `src/connectors/global_remote.py` (Jobicy, Himalayas, Remotive APIs).
- [x] **T010**: Write unit and mock integration tests for connectors in `tests/test_connectors.py` and verify.

### Phase 3: Gating, Normalization & Deduplication Pipeline
- [x] **T011**: Implement strict Contract Gate and Remote Gate in `src/pipeline/gater.py`.
- [x] **T012**: Implement currency and day rate normalizer in `src/pipeline/normalizer.py` (converting GBP, USD, AED, SAR to daily EUR; identifying $\ge €700$/day).
- [x] **T013**: Implement SHA-256 deduplication and staleness filter in `src/pipeline/deduplicator.py`.
- [x] **T014**: Write unit tests in `tests/test_gater.py`, `tests/test_normalizer.py`, and `tests/test_deduplicator.py` and verify.

### Phase 4: Candidate CV Profile & AI Semantic Evaluator
- [x] **T015**: Encode Alaa Eddine Roucadi's CV & target personas in `src/evaluator/candidate_profile.py`.
- [x] **T016**: Implement deterministic offline rule-based scoring in `src/evaluator/rule_fallback.py`.
- [x] **T017**: Implement Gemini 1.5 Flash LLM evaluator in `src/evaluator/gemini_evaluator.py` with prompt engineering and pitch hook generation.
- [x] **T018**: Write unit tests for scoring and hook generation in `tests/test_evaluator.py` and verify.

### Phase 5: Telegram Alert Dispatcher & Pipeline Orchestration
- [x] **T019**: Implement Telegram alert dispatcher in `src/alerts/telegram.py` with formatted Markdown messages.
- [x] **T020**: Implement end-to-end pipeline orchestrator in `src/pipeline/orchestrator.py` connecting connectors, gating, deduplication, scoring, storage, and alerts.
- [x] **T021**: Write integration tests for end-to-end pipeline in `tests/test_pipeline.py` and verify.

### Phase 6: Web Radar Dashboard & CLI Interface
- [x] **T022**: Implement rich terminal CLI in `src/cli.py` (`scan`, `list`, `stats`, `test-alert`, `serve`).
- [x] **T023**: Implement FastAPI web dashboard in `src/ui/app.py` and responsive anti-slop HTML/CSS in `src/ui/templates/index.html`.
- [x] **T024**: Test CLI and Web Radar endpoints for search, filtering, and rate badge display.

### Phase 7: Verification, Live Testing & Audit Report
- [x] **T025**: Run the full test suite with `py -m pytest tests/ -v`.
- [x] **T026**: Execute a live scan and verify data persistence in `data/radar.db`.
- [x] **T027**: Finalize documentation and create comprehensive verification report.
