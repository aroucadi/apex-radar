# Feature Specification: Remote AI Contract Radar Engine

**Feature Branch**: `001-contract-radar`  
**Target User**: Alaa Eddine Roucadi (Technical Delivery Lead & Senior Agile Coach | AI-Augmented SDLC & Scaled Delivery)  
**Created**: 2026-11-24  
**Status**: Approved  

---

## 1. Product Vision & Outcome

**"For Alaa Eddine Roucadi, an elite Technical Delivery Lead and AI-Augmented SDLC pioneer seeking high-ticket B2B freelance mandates, the Remote AI Contract Radar is an automated intelligence system that discovers, filters, scores, and alerts on 100% remote AI contract and delivery opportunities across Europe, MENA, and Global Tech hubs, delivering daily Tier-A leads directly to his Telegram before they are inundated with applicants."**

---

## 2. User Scenarios & Prioritized Journeys

### User Story 1 - Multi-Region Ranked Ingestion & Strict Gating (Priority: P1 - Core MVP)
As Alaa, I want the system to continuously ingest job postings from European/UK contract boards, GCC/MENA hubs, and Global remote platforms, immediately discarding permanent employment and non-remote roles, so that only genuine remote freelance opportunities enter the pipeline.

- **Why this priority**: Without strict gating, contract discovery is polluted with thousands of irrelevant permanent (CDI) or rigid on-site postings.
- **Independent Test**: Run connectors on live/mock feeds; verify that 100% of saved listings have `is_remote == True` and `is_contract == True`.

**Acceptance Scenarios**:
1. **Given** a raw feed containing a mix of permanent and freelance jobs, **When** the gating pipeline runs, **Then** all CDI/Festanstellung listings without freelance indicators are quarantined with reason `not_contract`.
2. **Given** a contract role that requires 3 days/week on-site in London or Frankfurt, **When** the remote gate checks it, **Then** it is rejected with reason `not_remote`.
3. **Given** a 100% remote freelance posting from Europe/UK, GCC, or Global feeds, **When** passed through the gates, **Then** it is normalized and saved.

---

### User Story 2 - Semantic Fit Scoring & Outreach Hook Generation (Priority: P2 - Intelligence)
As Alaa, I want the engine to evaluate every gated contract against my specific CV (AI-Augmented SDLC, MCP, Jira/Confluence agentic workflows, SAFe/LeSS in tier-1 banking/media) using an LLM (Gemini Flash), assigning a 0-100 fit score and drafting a 2-sentence executive outreach hook.

- **Why this priority**: Generic keyword matching cannot distinguish between a junior prompt engineer and a high-ticket Technical Delivery Lead. Semantic scoring provides instant triage and ready-to-send pitches.
- **Independent Test**: Feed 5 diverse contract descriptions; verify that an "AI Delivery Lead" role scores $\ge 85$ (Tier-A) with relevant strengths (e.g. MCP, Jira agents, Banking Agile), while a junior frontend dev scores $<50$.

**Acceptance Scenarios**:
1. **Given** an AI delivery / SDLC / agile scaling contract, **When** scored, **Then** the system outputs a `fit_score` $\in [0, 100]$, assigns `Tier-A` ($\ge 85$), `Tier-B` ($70-84$), or `Tier-C` ($<70$), extracts top 3 matching strengths, and produces a tailored 2-sentence outreach hook.
2. **Given** Gemini API is unavailable, **When** scoring runs, **Then** a deterministic rule-based fallback evaluator takes over gracefully without crashing.

---

### User Story 3 - Instant Telegram Push Delivery (Priority: P3 - Action Trigger)
As Alaa, I want Tier-A opportunities ($\ge 85\%$ fit) pushed directly to my private Telegram channel/bot with key metrics (Role, Company, Location, Rate, Match Strengths, Direct URL, and Outreach Hook), so that I can apply or reach out to the hiring manager within minutes.

- **Why this priority**: The best contracts receive hundreds of proposals within 24 hours. Instant phone push ensures first-mover advantage.
- **Independent Test**: Dispatch a synthetic Tier-A contract event; verify the Telegram message is formatted with Markdown, emojis, rate highlights, and clickable links.

**Acceptance Scenarios**:
1. **Given** a newly evaluated contract with `fit_score >= 85`, **When** the dispatcher runs, **Then** an alert is pushed to Telegram and recorded in `alert_history` to prevent duplicate alerts.
2. **Given** a posting with `fit_score < 85`, **When** the dispatcher runs, **Then** it is saved in the database for browsing but no Telegram push notification is sent.

---

### User Story 4 - Commercial Tiering & Visual Radar Dashboard (Priority: P4 - Experience)
As Alaa, I want a clean, aesthetic, anti-slop Web & CLI Radar Dashboard that displays all active contracts, highlighting and prioritizing contracts offering $\ge €700$/day (or equivalent £/$), while still allowing me to browse and filter by rate, region, and role persona.

- **Why this priority**: Allows deep exploration of the pipeline, tracking trends across Europe, MENA, and Global tech, and inspecting Tier-B roles that might have exceptional scopes.
- **Independent Test**: Launch the dashboard, verify that contracts with rates $\ge €700$/day are badged as "High-Yield Tier", and verify filtering by region (Europe/UK, GCC/MENA, Global) and role persona.

**Acceptance Scenarios**:
1. **Given** 50 contracts in the database, **When** viewing the radar, **Then** contracts $\ge €700$/day appear with distinctive badges and default high sort order.
2. **Given** contracts with unstated or lower rates, **When** filtered, **Then** they remain visible and searchable with their fit scores clearly indicated.

---

## 3. Functional Requirements

### Sourcing & Ingestion (FR-001 - FR-008)
- **FR-001**: System MUST provide modular connectors for three geographic tiers:
  - **Tier 1 (Europe & UK)**: Free-Work, JobServe UK, Freelancermap EU.
  - **Tier 2 (GCC & MENA)**: Bayt, GulfTalent, regional remote portals.
  - **Tier 3 (Global Remote)**: Himalayas API, Jobicy API, Remotive API, WeWorkRemotely, YC/Wellfound feeds.
- **FR-002**: Connectors MUST extract full job titles, companies, locations, compensation (if present), publication dates, direct URLs, and complete job description text.
- **FR-003**: System MUST support rate limiting, exponential backoff (up to 5 retries), and disk-based raw response caching.

### Gating & Normalization (FR-009 - FR-015)
- **FR-004**: System MUST apply a strict **Contract Gate**: listing must contain positive contract/freelance indicators (*contract, freelance, b2b, contractor, interim, fractional, tjm, daily rate, day rate, outside ir35*) and MUST NOT be solely a permanent full-time employment advert (*cdi, festanstellung, permanent only*).
- **FR-005**: System MUST apply a strict **Remote Gate**: listing must support 100% remote delivery (*worldwide, emea, europe remote, work from anywhere*) and MUST NOT demand mandatory hybrid or on-site presence.
- **FR-006**: System MUST parse and standardize compensation into daily rate equivalent in EUR, converting GBP and USD using standard reference exchange rates.
- **FR-007**: System MUST generate a deterministic SHA-256 fingerprint for each posting (`title + company + clean_desc[:300]`) and deduplicate.
- **FR-008**: System MUST quarantine postings older than 30 days as stale "ghost jobs".

### Evaluation & Intelligence (FR-016 - FR-022)
- **FR-009**: System MUST evaluate full job descriptions against Alaa Eddine Roucadi's CV persona using Gemini Flash API (with deterministic local rule-based fallback).
- **FR-010**: System MUST calculate a numerical `fit_score` ($0-100$) and assign a tier:
  - **Tier-A**: $\ge 85$
  - **Tier-B**: $70 - 84$
  - **Tier-C**: $< 70$
- **FR-011**: System MUST generate a tailored 2-sentence cold outreach message opening for Tier-A leads.
- **FR-012**: System MUST categorize each contract into one of the 4 target personas:
  1. *AI Delivery Lead / GenAI Program Director*
  2. *AI-Augmented SDLC Architect / Developer Productivity*
  3. *Enterprise Agile & Scaling Coach (FinTech/Banking/LeSS/SAFe)*
  4. *Fractional Head of Delivery (Scaleups)*

### Delivery & User Interfaces (FR-023 - FR-030)
- **FR-013**: System MUST send instant Telegram notifications for all Tier-A contracts via the Telegram Bot API.
- **FR-014**: System MUST provide an interactive Web Dashboard (FastAPI/HTML/Tailwind/Vanilla JS) with anti-slop visual aesthetics (Obsidian & Phosphor palette, Syne + Plus Jakarta Sans typography, instant filtering, rate badges).
- **FR-015**: System MUST provide an interactive CLI tool (`radar scan`, `radar list`, `radar test-alert`, `radar show <id>`) with Rich terminal formatting.
- **FR-016**: System MUST record all processed postings in an embedded database (`data/radar.db`) with full audit history and run metrics.

---

## 4. Edge Cases & Boundary Conditions
1. **Unstated Day Rates**: Many high-ticket contracts do not state a day rate publicly. The system MUST NOT drop unstated rates; it must estimate rate potential based on company type, seniority, and skill rarity, flagging it as `Rate: Negotiable / Not Disclosed`.
2. **Multi-Currency Normalization**: Handle GBP (£), EUR (€), USD ($), and AED/SAR with standard daily rate equivalencies:
   - £1.00 $\approx$ €1.17
   - $1.00 $\approx$ €0.92
   - AED 1.00 $\approx$ €0.25
   - Hourly rates multiplied by 8 to yield standard daily rate (TJM).
3. **API Rate Limiting & Outages**: If an external job board rate limits or fails, the pipeline logs the warning, skips that connector, and completes the remaining connectors without failing the whole run.
4. **Duplicate Reposts**: If a recruitment agency reposts the exact same role under a new URL 3 days later, the SHA-256 fingerprint matches existing records and skips re-evaluating or re-alerting.

---

## 5. Non-Functional Requirements
- **Performance**: Full daily scan of $\approx 500$ raw candidates completed in $< 3$ minutes.
- **Cost**: $0/month infrastructure cost using local execution / GitHub Actions + free Gemini API quota + free Telegram Bot API.
- **Maintainability**: Clean, modular code with strict Separation of Concerns (Connectors, Gating, Deduplication, Evaluator, Storage, Notification, UI).
- **Test Coverage**: Comprehensive unit test suite covering connectors, parsers, gating logic, and scoring fallback.
