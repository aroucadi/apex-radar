# Security Policy

Apex Radar is dedicated to preserving the privacy and security of our users and contributors.

---

## Reporting a Vulnerability

If you discover a security vulnerability or potential risk within **Apex Radar**, please report it responsibly:

- **E-Mail**: [security@apex-radar.dev](mailto:security@apex-radar.dev) or directly to the primary maintainer at [aroucadi@gmail.com](mailto:aroucadi@gmail.com).
- **GitHub Private Vulnerability Reporting**: You may also submit a report privately via GitHub's [Security Advisories](https://github.com/aroucadi/apex-radar/security/advisories/new) feature.

**Please do not disclose security issues or vulnerabilities in a public GitHub issue or discussion.**

### What to Include in Your Report
To help us investigate and patch the vulnerability quickly, please include:
1. Description of the vulnerability and its potential operational impact.
2. Step-by-step instructions or minimal reproducible proof-of-concept (PoC).
3. Affected versions, operating systems, and environment details.
4. Any proposed remediations or patches if you have developed one.

We will acknowledge receipt of your report within 48 hours and provide status updates on patch deployment.

---

## Supported Versions

Security updates and bug fixes are actively provided for the following releases:

| Version | Supported | Notes |
| :--- | :--- | :--- |
| `1.0.x` | :white_check_mark: | Current active release branch (`main`) |
| `< 1.0.0` | :x: | Legacy pre-release development branches |

---

## Security Architecture & Local Privacy Boundary

Apex Radar is engineered with a strict **Local-First, Privacy-Centric Architecture**:

1. **100% Local Storage**: Candidate resumes, ingested postings, scoring weights, and outreach proposals are stored exclusively in your local SQLite database (`data/radar.db`). Zero telemetry, analytics, or user data is transmitted to third-party tracking servers.
2. **Hermetic Scraping & Sandboxing**: When probing external URLs, the engine utilizes a DOM-free content reducer that strips scripts, tracking pixels, and iframes before processing.
3. **No Credential Exfiltration**: API keys (such as `GEMINI_API_KEY`) and personal profiles are loaded strictly from local `.env` configuration and never logged or exposed in client responses.
4. **Deterministic Pre-Filters**: Rate verification scripts (`verify_opportunity.py`) are zero-dependency standard library scripts designed to execute safely in read-only sandboxes.
