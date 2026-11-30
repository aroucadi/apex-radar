# CLEANUP & REPOSITORY SIMPLIFICATION REPORT

## 1. Actual Changes Executed

### 1.1 Files Deleted (2 files, 245 lines removed)
- `src/alerts/multi_dispatcher.py` (136 lines): Unreferenced dispatcher; duplicated `telegram.py` with dead `webhook_url` arg.
- `src/pipeline/repair_rates.py` (109 lines): Obsolete one-off DB data repair script mistakenly left in production pipeline package.

### 1.2 Classes, Models & Functions Removed (8 items, 99 lines removed)
- `DealInteraction` in `src/models/evaluation.py`: Unused Pydantic model.
- `to_candidate_profile_dict()` in `src/models/user_profile.py`: Dead dictionary converter.
- `is_duplicate()` in `src/pipeline/deduplicator.py`: Uncalled DB check method.
- `get_user_exclusion_keywords()` in `src/pipeline/feedback_loop.py`: Dead getter.
- `register_remote_pattern()` in `src/pipeline/gater.py`: Unused dynamic regex registration.
- `extract_with_categories()` in `src/pipeline/matcher.py`: Unreferenced category extractor.
- `extract_skills()` in `src/pipeline/matcher.py` and `__all__` in `src/pipeline/__init__.py`: Dead public export.
- `register_skills_batch()` in `src/pipeline/skills_taxonomy.py`: Unused batch registration helper.

### 1.3 Unused Imports Cleaned (10 instances)
- `src/alerts/telegram.py`: Removed unused `timezone`.
- `src/cli.py`: Removed unused `settings`.
- `src/connectors/dach_adzuna.py`: Removed unused `hashlib`.
- `src/evaluator/cv_parser.py`: Removed unused `BinaryIO`.
- `src/evaluator/rule_fallback.py`: Removed unused `CANDIDATE_PROFILE`.
- `src/models/evaluation.py`: Removed unused `Any`.
- `src/pipeline/feedback_loop.py`: Removed unused `UserProfile`.
- `src/pipeline/matcher.py`: Removed unused `Any`.
- `src/pipeline/orchestrator.py`: Removed unused `hashlib` and `settings`.

### 1.4 Dependencies Removed (`requirements.txt`)
- Removed `lxml>=5.0.0`: Unused C-extension package; connectors use built-in `html.parser` and `xml.etree.ElementTree`.
- Removed `pytest-asyncio>=0.23.0`: Unused; all 113 tests are synchronous. Eliminated PytestDeprecationWarning.

### 1.5 Container & Packaging Hygiene
- Updated `.dockerignore` to exclude:
  - `data/*.db*` (prevents baking 35MB+ local SQLite database into production container).
  - `data/cache/` (prevents baking scraper cache into container image).
  - `data/test_*.json` (excludes test artifacts).
- Aligned `.github/workflows/daily_scan.yml`:
  - Corrected `MIN_TARGET_DAY_RATE_EUR: 700` to `MIN_HIGH_YIELD_RATE_EUR: 700` to match `src/config.py`.

### 1.6 Duplicate Implementations Consolidated
- Consolidated `_clean_html()` and `_find_elem()` into `BaseConnector` (`src/connectors/base.py`):
  - Removed duplicate implementations from `src/connectors/europe_uk.py` (-13 lines).
  - Removed duplicate implementations from `src/connectors/gcc_mena.py` (-13 lines).
  - Removed duplicate `_clean_html()` from `src/connectors/global_remote.py` (-6 lines).
  - Removed duplicate `_clean_html()` from `src/connectors/switzerland_dach.py` (-6 lines).

### 1.7 Frontend & UI Handlers Repaired
- `src/ui/templates/index.html`:
  - Implemented missing `resetFilters()` function to clear rate slider, search inputs, and reload leads.
  - Corrected broken empty state CTA `onclick="triggerScanModal()"` -> `onclick="triggerRadarSync()"`.
  - Removed dead `window.trackEvent` wrapper.
- `src/ui/templates/pipeline.html`:
  - Removed phantom `{% include "deal_card.html" ignore missing %}` and dead `{% if not deal_card_rendered %}` conditional block.
- `src/ui/app.py`:
  - Demoted high-volume telemetry logging from `logger.info` to `logger.debug`.

### 1.8 Security & Schema Reliability Hardening
- `src/alerts/telegram.py`:
  - Redacted Telegram bot token from error logs when `httpx` encounters connection or HTTP errors.
- `src/connectors/base.py`:
  - Fixed HTTP 429 backoff branch to assign `last_error = f"HTTP 429 Too Many Requests on {url}"` preventing `None` log messages.
- `src/storage/database.py`:
  - Added `is_agency`, `agency_name`, `leverage_data`, `decision_maker_data` to initial `CREATE TABLE contract_leads` DDL.
  - Added `notes`, `actual_rate_eur`, `feedback_reason` to initial `CREATE TABLE user_lead_interactions` DDL.
- `src/storage/firestore_db.py`:
  - Implemented `get_cohort_telemetry()` to achieve 100% interface parity with SQLite backend.

---

## 2. Verification Results Table

| Check | Before Cleanup | After Cleanup | Status |
| :--- | :--- | :--- | :---: |
| **Unit & Integration Tests (`pytest`)** | 113 passed in 111.04s | 113 passed in 142.68s | **PASSED (100%)** |
| **Test Deprecation Warnings** | 1 (`pytest-asyncio` warning) | 0 warnings | **RESOLVED** |
| **Anti-Generic UX Quality Gate** | 0 findings (Clean) | 0 findings (Clean) | **PASSED** |
| **Funnel & Telemetry Scanner** | 0 issues (Passed) | 0 issues (Passed) | **PASSED** |
| **Product Shaper Scope Gate** | 0 findings (Clean) | 0 findings (Clean) | **PASSED** |
| **Git Working Tree Hygiene** | Clean | Focused cleanup changes only | **VERIFIED** |

---

## 3. Metrics Summary

- **Files Removed**: 2 files (`src/alerts/multi_dispatcher.py`, `src/pipeline/repair_rates.py`)
- **Total Lines Deleted**: 421 lines removed across 29 files
- **Dependencies Removed**: 2 packages (`lxml`, `pytest-asyncio`)
- **Container Size Reduction**: Excluded 35MB+ local database files from Docker build context
- **Regressions Introduced**: 0
