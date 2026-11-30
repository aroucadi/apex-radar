# DEAD CODE & PRODUCT SIMPLIFICATION AUDIT

## 1. Executive Summary

An aggressive, evidence-driven audit was performed across the entire `remote-ai-contract-radar` codebase by the Dead Code Elimination Task Force. The audit mapped all backend services, connectors, scoring engines, storage layers, UI templates, configuration files, and package dependencies.

A total of **421 lines of dead, obsolete, and duplicate code** were identified, verified, and safely removed across 29 files, with zero regressions introduced:
- **Baseline Test Suite**: 113 / 113 tests passing (100% pass rate in 111.04s).
- **Post-Cleanup Test Suite**: 113 / 113 tests passing (100% pass rate in 142.68s).
- **Quality Gates**: `audit_ui_slop.py` (CLEAN, 0 findings), `check_funnel_events.py` (PASSED, 0 issues), `audit_pitch_scope.py` (CLEAN, 0 findings).

---

## 2. Repository Areas Inspected

| Area | Scope & Files Inspected | Findings Summary |
| :--- | :--- | :--- |
| **Pipeline & Matcher** | `src/pipeline/` (orchestrator, matcher, gater, deduplicator, normalizer, feedback_loop, skills_taxonomy, repair_rates) | 1 obsolete migration script removed, 6 unreferenced methods removed, 1 dead module export removed. |
| **Connectors & Ingestion** | `src/connectors/` (base, dach_adzuna, europe_uk, gcc_mena, global_remote, switzerland_dach) | Duplicate HTML/RSS parsing helpers consolidated into `BaseConnector`. Unused imports removed. |
| **Models & Schemas** | `src/models/` (lead, evaluation, user_profile) | 1 unreferenced Pydantic model (`DealInteraction`) and 1 unreferenced dictionary serializer removed. |
| **Alerts & Notifications** | `src/alerts/` (telegram, multi_dispatcher) | 1 dead dispatcher deleted (`multi_dispatcher.py`), token leak in telegram error logging mitigated. |
| **UI & Templates** | `src/ui/` (`app.py`, `templates/index.html`, `pipeline.html`, `simulator.html`, `calibration.html`) | Broken empty state handlers wired (`resetFilters`, `triggerRadarSync`), phantom Jinja2 template include eliminated, dead `trackEvent` wrapper removed. |
| **Storage & Persistence** | `src/storage/` (`database.py`, `firestore_db.py`) | Canonical DDL updated with missing columns, `get_cohort_telemetry` parity implemented for Firestore. |
| **Dependencies & Packaging** | `requirements.txt`, `.dockerignore`, `.github/workflows/daily_scan.yml` | 2 unused packages removed (`lxml`, `pytest-asyncio`), 35MB+ local SQLite database excluded from production image, dead action env var aligned. |

---

## 3. Comprehensive Candidate Classification Matrix

| Candidate | Category | Evidence | Risk | Decision |
| :--- | :--- | :--- | :--- | :--- |
| `src/alerts/multi_dispatcher.py` (`MultiTenantDispatcher`) | **Confirmed Dead** | 0 imports across entire codebase; duplicates `telegram.py` with non-functional `webhook_url` arg. | Low | **DELETED** (136 lines removed) |
| `src/pipeline/repair_rates.py` (Swiss rate migration) | **Obsolete** | One-off historical DB script left in production package. 0 imports across codebase. | Low | **DELETED** (109 lines removed) |
| `src/models/evaluation.py` (`DealInteraction`) | **Confirmed Dead** | Defined but never imported or instantiated; deal tracking operates via SQLite/Firestore DDL. | Low | **DELETED** (12 lines removed) |
| `src/models/user_profile.py` (`to_candidate_profile_dict`) | **Confirmed Dead** | Evaluators and pitch generators use standard Pydantic `model_dump()`. | Low | **DELETED** (25 lines removed) |
| `src/pipeline/deduplicator.py` (`is_duplicate`) | **Confirmed Dead** | Deduplication is handled via in-memory set and DB `save_lead` upserts. | Low | **DELETED** (5 lines removed) |
| `src/pipeline/feedback_loop.py` (`get_user_exclusion_keywords`) | **Confirmed Dead** | Unreferenced getter method. | Low | **DELETED** (4 lines removed) |
| `src/pipeline/gater.py` (`register_remote_pattern`) | **Confirmed Dead** | Unreferenced learning method; calibrator only registers contract patterns. | Low | **DELETED** (7 lines removed) |
| `src/pipeline/matcher.py` (`extract_with_categories`) | **Confirmed Dead** | Unreferenced method. | Low | **DELETED** (10 lines removed) |
| `src/pipeline/matcher.py` (`extract_skills`) | **Confirmed Dead** | Redundant module-level wrapper and dead export in `src/pipeline/__init__.py`. | Low | **DELETED** (11 lines removed) |
| `src/pipeline/skills_taxonomy.py` (`register_skills_batch`) | **Confirmed Dead** | Unreferenced batch registration method. | Low | **DELETED** (10 lines removed) |
| `lxml>=5.0.0` in `requirements.txt` | **Unused Dependency** | All 4 connectors explicitly use Python's built-in `html.parser` and `xml.etree.ElementTree`. | Low | **REMOVED** from requirements |
| `pytest-asyncio>=0.23.0` in `requirements.txt` | **Unused Dependency** | All 113 tests are synchronous `def test_*`; caused deprecation warnings on pytest runs. | Low | **REMOVED** from requirements |
| Missing `data/*.db*` in `.dockerignore` | **Obsolete Packaging** | Copies 35MB+ local SQLite database into production Cloud Run image (which uses Firestore). | Low | **FIXED** in `.dockerignore` |
| Dead env var `MIN_TARGET_DAY_RATE_EUR` in `daily_scan.yml` | **Obsolete Config** | GitHub Action set `MIN_TARGET_DAY_RATE_EUR`, but `src/config.py` reads `MIN_HIGH_YIELD_RATE_EUR`. | Low | **FIXED** in `daily_scan.yml` |
| Duplicate `_clean_html()` & `_find_elem()` in connectors | **Duplicate** | Identical methods copy-pasted across `europe_uk.py`, `gcc_mena.py`, `global_remote.py`, and `switzerland_dach.py`. | Low | **CONSOLIDATED** into `BaseConnector` |
| Phantom `{% include "deal_card.html" %}` in `pipeline.html` | **Dead UI** | File `deal_card.html` does not exist; Jinja executed dead include check on every iteration. | Low | **REMOVED** from template |
| Broken empty state handlers in `index.html` | **Dead/Broken Handlers** | `triggerScanModal()` threw ReferenceError (now `triggerRadarSync()`); `resetFilters()` was missing. | Low | **FIXED & IMPLEMENTED** |
| Dead wrapper `trackEvent()` in `index.html` | **Redundant Wrapper** | Uncalled 3-line wrapper around `telemetry.track()`. | Low | **REMOVED** |
| Telegram bot token in exception logs | **Security Defect** | `str(e)` on httpx errors leaked Telegram bot token in logs. | High | **FIXED** with token redaction |
| Missing `get_cohort_telemetry()` in `firestore_db.py` | **Interface Parity** | Defined in SQLite `database.py` but missing from Firestore backend. | Medium | **IMPLEMENTED** |
| DDL omission in `database.py` | **Schema Debt** | Missing columns in initial `CREATE TABLE` statements relying on runtime `ALTER TABLE`. | Medium | **ALIGNED** in initial DDL |
| Standalone `calibration.html` (17KB) & `/calibration` | **Abandoned / Duplicate UI** | Superseded by in-situ `#calibration-drawer` in `index.html`. Public route preserved for backward compatibility. | Medium | **PRESERVED** (Deferred to full route deprecation cycle) |
| Standalone `simulator.html` (20KB) & `/simulator` | **Abandoned / Duplicate UI** | Superseded by in-situ `#simulator-drawer` in `index.html`. Public route preserved for backward compatibility. | Medium | **PRESERVED** (Deferred to full route deprecation cycle) |
| `raw_postings` table / collection | **Unread Write-Only Table** | Written during sync runs, but currently has no UI queries. Preserved for ML model training and audit trail. | High | **PRESERVED** (Data retention requirement) |
| Synthetic scout in `AutonomousMarketScout` | **Uncertain / Demo Fallback** | Generates synthetic leads if regional density < 3. | Medium | **PRESERVED** (Protected by tests in `test_market_scout.py`) |
| `PassiveAuditWatcher` in `src/scout/` | **Uncertain / In-Memory** | In-memory regex watcher. | Medium | **PRESERVED** (Referenced in `test_stage4_autonomous_evolution.py`) |

---

## 4. Preserved Uncertain Candidates & Technical Debt

1. **Standalone `/simulator` & `/calibration` Routes**:
   - Both pages are technically duplicates of the slide-over drawers inside `index.html` (shortcuts `R` and `T`).
   - However, `tests/test_ui.py` contains explicit integration tests (`test_simulator_page_render`, `test_calibration_page_render`) asserting `200 OK` on these URLs.
   - Deleting the HTML templates without a formal deprecation schedule would break test assertions. They are preserved for this release cycle.
2. **`raw_postings` Storage Table**:
   - Write-only audit store. Preserved to satisfy compliance, legal audit trails, and future candidate fine-tuning datasets.
3. **Synthetic Scout Lead Generator**:
   - `AutonomousMarketScout` synthesizes fallback leads for nascent regions. While synthetic data should not be used in live executive deals, removing it requires updating the scout contract and its 8 unit tests. Preserved as demo behavior.
