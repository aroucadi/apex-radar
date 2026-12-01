# Contributing to Apex Radar

Contributions are welcome through GitHub pull requests! We appreciate your help in making **Apex Radar** the premier self-hosted contract intelligence engine.

---

## 📋 Code of Conduct

All contributors and participants are expected to follow our [Code of Conduct](CODE_OF_CONDUCT.md). Please report unacceptable behavior to [aroucadi@gmail.com](mailto:aroucadi@gmail.com).

---

## 🛠️ Development Setup (< 60 Seconds)

```bash
# 1. Clone repository
git clone https://github.com/aroucadi/apex-radar.git
cd apex-radar

# 2. Set up virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# 3. Install core & development dependencies
pip install -r requirements.txt
pip install pytest ruff

# 4. Copy environment configuration
cp .env.example .env
```

---

## 🧪 Testing & Code Quality Gates

Before opening a pull request, ensure all tests and linting checks pass locally:

```bash
# Run full automated regression suite (134+ tests)
py -m pytest

# Run Ruff linter and code formatting verification
py -m ruff check src tests scripts

# (Optional) Verify skill quality using NVIDIA SkillEvaluator
skilleval tier1 .agents/skills/apex-radar
```

All contributions must strictly satisfy:
- **100% Test Pass Rate**: Zero broken imports, flaky assertions, or regressions.
- **Zero Dead Code**: No unused imports, lingering debug statements, or orphaned files.
- **Hermetic Tests**: Unit tests must never issue live blocking network requests. Use mock responses for external ATS endpoints.

---

## 🔌 Adding a New ATS or Regional Connector

To add support for a new job board, ATS platform, or regional feed:

1. Subclass `BaseConnector` in `src/connectors/`.
2. Implement `fetch_postings() -> list[RawPosting]` with robust error handling and HTML sanitization.
3. If adding company boards for supported ATS platforms (Greenhouse, Lever, Ashby), register board tokens in `UniversalATSConnector.DEFAULT_BOARDS` or via `add_company_board()`.
4. Add unit test coverage in `tests/test_connectors.py` or `tests/test_universal_ats.py`.

---

## 📜 Pull Request Guidelines

1. **Keep Changes Focused**: Each pull request should address a single feature or bug fix. Limit changes to under 5 key files when possible.
2. **Conventional Commits**: Format commit messages semantically:
   - `feat(...)`: New connector, scoring dimension, or pipeline capability.
   - `fix(...)`: Bug fix in parsing, rate conversion, or UI rendering.
   - `test(...)`: Additional unit or regression tests.
   - `docs(...)`: Documentation or example updates.
3. **Sign Your Work (DCO)**: We follow the Developer Certificate of Origin (DCO). Sign off on your commits with `-s`:
   ```bash
   git commit -s -m "feat(connector): add workable ats connector"
   ```

---

## 🔒 Security Vulnerabilities

Please **do not** disclose security vulnerabilities through public GitHub issues. Follow the private reporting process outlined in our [Security Policy](SECURITY.md).
