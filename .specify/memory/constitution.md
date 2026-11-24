# Remote AI Contract Radar Constitution
<!-- Project Constitution: Specification-Driven Development Rules for Remote AI Contract Radar -->

## Core Principles

### I. High-Signal Contract & Remote Strictness (Non-Negotiable)
Every job candidate that enters the pipeline must be rigorously verified against two hard gates:
1. **Contract/Freelance Gate**: The listing must represent a B2B, freelance, contract, daily rate (TJM), interim, or fractional mandate. Permanent-only (CDI/Festanstellung) listings are quarantined.
2. **Remote Gate**: The listing must support 100% remote delivery (Global Remote, EMEA timezones $\pm 2$h, or Europe-wide remote). Strict on-site or non-EMEA residency requirements are rejected.

### II. Persona-Calibrated Semantic Scoring
Evaluation is not a generic keyword search; it is calibrated specifically to **Alaa Eddine Roucadi's profile**:
- Technical Delivery Lead & Senior Agile Coach (10+ years, Tier-1 Banking, Media).
- AI-Augmented SDLC Pioneer (Agentic Jira/Confluence workflows, Model Context Protocol - MCP, automated BDD).
- Scaled Delivery Architect (SAFe, LeSS, Spotify Model, Alignify flow telemetry).
- Software Engineering Craftsman (Clean Architecture, Microservices, CI/CD, Python, AWS).
The engine produces:
- A quantitative Fit Score ($0 - 100$).
- A Categorical Tier: **Tier-A** ($\ge 85$), **Tier-B** ($70 - 84$), **Tier-C** ($< 70$).
- Key matched strengths and a customized 2-sentence executive outreach hook.

### III. Multi-Regional Sourcing Hierarchy
Connectors are organized and prioritized according to market value and geography:
- **Priority 1 (Europe & UK)**: Primary focus on high-yield European B2B and UK contract markets (JobServe UK, Free-Work France, Freelancermap EU).
- **Priority 2 (GCC & MENA)**: Regional remote advisory and digital transformation mandates across UAE, Saudi Arabia, and North Africa.
- **Priority 3 (Global Remote)**: 100% remote global engineering and fractional delivery platforms (Himalayas, Jobicy, Remotive, WeWorkRemotely, YC/Wellfound).

### IV. Commercial Prioritization (No Data Left Behind)
- **No Hard Rate Elimination**: Postings with lower or unstated rates are never discarded, ensuring high-potential mandates with exciting scopes are captured.
- **Visual Tiering**: The radar visually prioritizes and highlights contracts offering **$\ge €700$/day** (or $\ge £600$/day or $\ge \$10,000$/month) as primary targets.

### V. Deduplication & Staleness Defense
- **Content-Hash Fingerprinting**: Every listing is assigned a SHA-256 hash of its normalized title, company, and core description to eliminate duplicate agency reposts.
- **Ghost-Job Quarantine**: Postings $>30$ days old without explicit verification of active hiring are quarantined to prevent wasted applicant effort.

### VI. Actionable Instant Delivery
- **Telegram Push Channel**: Tier-A leads ($\ge 85$ fit) trigger immediate formatted alerts to a private Telegram channel/bot with direct application URLs and pre-drafted pitch hooks.
- **Interactive Radar Interface**: A rich CLI and web interface allows full searching, filtering by day rate, country, tech stack, and contract type.

---

## Technical Architecture & Quality Standards
- **Language**: Python 3.13+ using modern type annotations and Pydantic v2 schemas.
- **Persistence**: Embedded SQLite / DuckDB storage for atomic local state, offline querying, and persistent deduplication history.
- **Testing**: 100% unit test coverage on normalization, fingerprinting, regex contract/remote gates, and parser fixtures.
- **API Resilience**: Async fetching (`httpx`), exponential backoff with jitter, rate-limit awareness, and cached raw responses.

**Version**: 1.0.0 | **Ratified**: 2026-11-24 | **Last Amended**: 2026-11-24
