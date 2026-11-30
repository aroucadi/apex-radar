# Contributing to Apex Radar

Thank you for your interest in contributing to **Apex Radar**! We welcome pull requests, bug reports, new job board/ATS connectors, and regional rate calibrations.

Apex Radar is engineered with high standards of reliability: zero dead code, deterministic gaters, layout-agnostic content extraction, and automated unit test verification.

---

## 🛠️ Development Setup (< 60 Seconds)

```bash
# 1. Clone repository
git clone https://github.com/your-org/remote-ai-contract-radar.git
cd remote-ai-contract-radar

# 2. Set up virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Copy environment configuration
cp .env.example .env
```

---

## 🧪 Testing & Code Quality Gates

Before opening a pull request, ensure all tests and linting checks pass:

```bash
# Run full automated test suite (134+ tests)
py -m pytest

# Run dead code and static hygiene check
ruff check src tests scripts --select F401,F841,B007
```

All contributions must maintain:
- **100% test pass rate**: No failing tests, broken imports, or missing dependencies.
- **Zero dead code**: No unused imports, unused local variables, or lingering debug prints.
- **Hermetic tests**: Unit tests must not make live blocking HTTP calls to third-party APIs.

---

## 🔌 Adding a New ATS or Regional Connector

To add support for a new job board, ATS platform, or regional feed:

1. Subclass `BaseConnector` in `src/connectors/`.
2. Implement `fetch_postings() -> list[RawPosting]` with robust error handling and HTML sanitization.
3. If adding public ATS boards (Greenhouse, Lever, Ashby), register the board tokens in `UniversalATSConnector.DEFAULT_BOARDS` or via `add_company_board()`.
4. Add corresponding unit tests in `tests/test_connectors.py` or `tests/test_universal_ats.py`.

---

## 📜 Pull Request Guidelines

1. **Feature Branches**: Create a descriptive feature branch (`feat/connector-workable`, `fix/rate-normalizer`).
2. **Conventional Commits**: Format commit messages semantically:
   - `feat(...)`: New connector, scoring dimension, or pipeline feature.
   - `fix(...)`: Bug fix in normalization, deduplication, or parsing.
   - `test(...)`: Additional unit or regression tests.
   - `docs(...)`: Documentation updates.
3. **Keep PRs Focused**: Avoid mega-PRs mixing refactoring with new features. Keep changes under 5 key files when possible.
