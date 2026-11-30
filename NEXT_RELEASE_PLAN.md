# APEX RADAR · NEXT RELEASE SPECIFICATION
## "THE SOVEREIGN CLOSER: End-to-End Deal Velocity & Universal Activation Engine"

**Product**: Apex Radar (`remote-ai-contract-radar`)  
**Active Branch Target**: `release/multi-tenancy-platform`  
**Milestone**: Wave 3 Release Specification & Spec-Driven Development (SDD) Walking Skeleton  
**Appetite Class**: Small Batch (2 Weeks · 10 Engineering Days)  
**Author**: Executive Task Force (SDD Architect, Staff Eng & CSO, VP Product, Lean Lead, Onboarding Lead, UX Lead)  
**Status**: APPROVED FOR IMMEDIATE EXECUTION  

---

## 1. EXECUTIVE SUMMARY & STRATEGIC CONTEXT

### 1.1 Executive Bet Name
**"THE SOVEREIGN CLOSER: End-to-End Deal Velocity & Universal Activation Engine"**

Apex Radar transforms from an introspective candidate showcase into a high-velocity, sovereign deal-closing weapon for elite independent tech and AI contractors. By eliminating fatal runtime defects, repairing broken DNA ingestion, bridging discovery directly to Economic Buyers, and instrumenting auditable feedback loops, this release unlocks complete commercial and operational activation.

---

### 1.2 YC 6 Forcing Questions Breakdown

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                 THE YC 6 FORCING QUESTIONS AUDIT                                 │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 1. Demand Reality      │ Senior contractors lose 15-20 hrs/week scouring fragmented job boards  │
│                        │ and being intermediated by recruiters skimming 20-35% agency margins.  │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ 2. Status Quo          │ Passive searching on LinkedIn/Indeed, cold-applying to generic ATS     │
│                        │ portals, and suffering 80%+ ghost rates without hiring manager access. │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ 3. Desperate Specificity│ Independent AI/Cloud/Cyber directors charging €700-€2,000/day across   │
│                        │ DACH, UK, EU, and GCC whose contracts expire in 30-60 days.             │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ 4. Narrowest Wedge     │ 1-Click DNA intake -> Top 3 Scored Contracts -> Pre-drafted Executive  │
│                        │ Strike InMail to Economic Buyer -> 1-Click Kanban Dispatch (<30s TTV). │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ 5. Observation / Truth │ Discovery is a commodity; deals are won or lost at the Strike.         │
│                        │ Bypassing intermediaries requires immediate access to the Economic     │
│                        │ Buyer armed with a high-conviction Statement of Work (SOW) angle.      │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ 6. Future-Fit          │ Sovereign execution terminal that continuously learns which companies  │
│                        │ buy and ghost, training an autonomous agent for high-yield consulting. │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 1.3 Ideal Customer Profile (ICP) Specification

| Dimension | Specification |
| :--- | :--- |
| **Target Persona** | Elite Independent Contractor, Fractional Director, Interim Executive, Advisory Partner |
| **Billing Horizon** | €700 to €2,000+ per day (B2B, Outside IR35, Portagë Salarial, Freelance PJ) |
| **Core Domains** | GenAI / LLMOps Engineering, Cloud / Platform Architecture, Fractional CISO, SOX / ITGC |
| **Target Regions** | Switzerland (FinTech/Pharma), UK / EU (Enterprise B2B), GCC / MENA (Sovereign Tech) |
| **Psych-Energy** | High skepticism toward recruiter spam; allergic to lengthy onboarding forms; values speed and executive leverage |
| **Critical Metric** | Time-to-Interview ($T_{\text{Interview}}$) and Net Realized Day Rate ($\ge €800/\text{day}$) |

---

### 1.4 Value Proposition & Target Outcomes
- **The Core Value Loop**: Candidate lands on `/` -> pastes LinkedIn bio/CV in Option B -> Radar parses DNA and surfaces top $\ge 80\%$ fit contracts in $<15$s -> Candidate clicks *"⚡ Fire & Track Deal"*, copying the executive InMail, deep-linking to the verified Economic Buyer, and dispatching the mandate into `/pipeline` -> Candidate logs interview or contract outcome, automatically refining their personalized radar.
- **Primary Business Goal**: Validate **LOFA-01** (Strike Proposal Conversion $\ge 15\%$) and **LOFA-02** (Willingness-to-Pay for Pro Radar) with a cohort of 30 senior contractors without building premature billing plumbing.

---

## 2. VERIFIED DIAGNOSTIC BASELINE & EVIDENCE AUDIT

### 2.1 Pytest Suite Baseline
- **Execution Command**: `py -m pytest`
- **Result**: **98 Passed** in 19.40 seconds across 17 test modules:
  - Connectors & Pipeline: `test_adzuna_connector.py` (3), `test_connectors.py` (9), `test_deduplicator.py` (2), `test_gater.py` (9), `test_geo_normalizer.py` (4), `test_normalizer.py` (10), `test_pipeline.py` (1), `test_role_classifier.py` (2), `test_market_scout.py` (8).
  - Multi-Tenant & Evaluator: `test_evaluator.py` (5), `test_matcher.py` (6), `test_multi_tenant.py` (7), `test_stage4_autonomous_evolution.py` (4).
  - Stage 5 Deal Engine & Storage: `test_stage5_deal_engine.py` (11), `test_storage.py` (3), `test_cli.py` (3), `test_ui.py` (11).
- **Integrity Baseline**: Zero regressions permitted against the existing 98 unit and integration tests.

---

### 2.2 Specialist Tool Audit Summaries

```
┌──────────────────────────────┬──────────────────┬─────────────────┬──────────────────────────────────────────────┐
│ Audit Script                 │ Execution Target │ Status          │ Core Finding / Defect Discovered             │
├──────────────────────────────┼──────────────────┼─────────────────┼──────────────────────────────────────────────┤
│ `check_funnel_events.py`     │ Project root     │ PASSED (Static) │ Surface scan found 5 events; live code audit │
│                              │                  │                 │ proved event payload naming mismatch.        │
├──────────────────────────────┼──────────────────┼─────────────────┼──────────────────────────────────────────────┤
│ `audit_ui_slop.py`           │ Project root     │ CLEAN (Static)  │ 0 CSS slop anti-patterns, but pipeline.html   │
│                              │                  │                 │ exhibits severe craft and layout defects.    │
├──────────────────────────────┼──────────────────┼─────────────────┼──────────────────────────────────────────────┤
│ `audit_pitch_scope.py`       │ Project root     │ SMELLS FOUND    │ Historical specs lacked breadboard flows and  │
│                              │                  │                 │ strict bounded Shape Up appetites.           │
├──────────────────────────────┼──────────────────┼─────────────────┼──────────────────────────────────────────────┤
│ `audit_mvp_scope.py`         │ Project root     │ CRITICAL        │ MT-002: ZERO persistent telemetry storage;   │
│                              │                  │ GATE FAILURE    │ /api/telemetry discards events to memory log.│
└──────────────────────────────┴──────────────────┴─────────────────┴──────────────────────────────────────────────┘
```

---

### 2.3 Deep Technical Defect Inventory (Root Causes & Locations)

```
┌──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                          VERIFIED DEFECT INVENTORY                                               │
├──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┤
│ 1. P0 Fatal JS Crash    │ File: src/ui/app.py:36-39 & src/ui/templates/index.html:2225-2226                      │
│                         │ Cause: `to_json_safe` returns unescaped string; Jinja2 autoescape converts `"` into   │
│                         │ `&#34;`. In browser `<script>`, causes `Uncaught SyntaxError: Unexpected token '&'`.   │
│                         │ Impact: Bricks all client-side JavaScript, modals, drawers, and filter chips on load.  │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────┤
│ 2. Fake Bio Fallback    │ File: src/ui/templates/index.html:2149-2178 (`submitGatewayCustomText`)               │
│                         │ Cause: Option B takes user's pasted resume/bio, but line 2176 hardcodes               │
│                         │ `renderGatewayMatches('alaa-roucadi')`. Discards user's DNA entirely.                  │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────┤
│ 3. Missing Upload Route │ File: src/ui/templates/index.html:2296 & src/ui/app.py                                 │
│                         │ Cause: Modal calls `fetch('/api/profile/upload-text')` with JSON; endpoint is missing  │
│                         │ from `app.py`, returning HTTP 404 and crashing Day Zero onboarding.                   │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────┤
│ 4. Telemetry Black Hole │ File: src/ui/templates/index.html:1908 & src/ui/app.py:167-175                         │
│                         │ Cause: Client sends `{ event_name: ... }`; server parses `payload.get("event")`.       │
│                         │ 100% of events logged as `"unknown"`. No SQLite persistence table exists (MT-002).     │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────┤
│ 5. ASGI Loop Freezing   │ File: src/ui/app.py:587-593 (`api_trigger_scan`)                                       │
│                         │ Cause: Synchronous `RadarOrchestrator.run_sync` runs directly inside `async def` on     │
│                         │ main event loop, freezing all HTTP requests for 3 minutes during connector runs.       │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────┤
│ 6. Amateur UI Interrupts│ File: src/ui/templates/pipeline.html:357, 360, 367, 382, 407                           │
│                         │ Cause: Crude `alert()`, `prompt()`, and disruptive `window.location.reload()` calls.   │
│                         │ Causes white screen flashes on every drag, drop, or stage advance in the Kanban board. │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────┤
│ 7. Mobile Kanban Stack  │ File: src/ui/templates/pipeline.html:117                                               │
│                         │ Cause: `grid-cols-1 md:grid-cols-2 lg:grid-cols-5` forces 5 columns with `min-h-[600px]`│
│                         │ to stack vertically, resulting in an unmanageable >3,000px scroll on mobile devices.   │
├─────────────────────────┼────────────────────────────────────────────────────────────────────────────────────────┤
│ 8. Speculative Vanity   │ File: src/storage/database.py:537-541 (`get_stats`)                                    │
│                         │ Cause: Computes speculative €2.5M "Gross Pipeline Value" by multiplying all active     │
│                         │ leads by 110 days, completely detached from actual stage progress or contractor bids.  │
└──────────────────────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

## 3. SHAPE UP RELEASE FRAMING & SCOPE ARMORING

### 3.1 Timebox & Team Capacity
- **Appetite Class**: **Small Batch (2 Weeks / 10 Engineering Days)**.
- **Resource Envelope**: 1 Senior Full-Stack Engineer + 0.5 Designer / QA Specialist.
- **Scope Contract**: Fixed-Time, Variable-Scope. Non-critical aesthetic enhancements are dropped if engineering falls behind schedule at Day 5.

---

### 3.2 Ryan Singer Breadboarding Map

```text
[1. Onboarding Gateway: #onboarding-gateway]
   │
   ├── Path A: Archetype Card (AI Delivery | Fractional CISO | SOX Lead)
   │      └── (Click Archetype) ──> {Set active demo profile} ────────────────────────┐
   │                                                                                  │
   └── Path B: Paste Resume / LinkedIn Bio (#gateway-quick-text)                      │
          └── (Click "Calibrate My Radar")                                            │
                 └── {POST /api/profile/upload-text: {"text": rawText}} ──────────────┤
                        └── {CVParser extracts DNA, scouts gaps, saves profile}       │
                                                                                      ▼
[2. Gateway Step 2 & 3: Instant Scored Matches & Aha Reveal] <────────────────────────┘
   │
   ├── (View Matched Mandates: Company, Day Rate Bracket, Fit Score >= 80%)
   ├── (Click "Copy Day 0 Strike Pitch")
   │      └── {Copy to clipboard + playTactileBeep + emit: aha_moment_reached}
   │
   └── (Click "Enter Full Radar Terminal")
          └── {Dismiss Gateway -> Reveal #main-cockpit calibrated to active user_id} ─┐
                                                                                      │
                                                                                      ▼
[3. Main Cockpit: #main-cockpit] <────────────────────────────────────────────────────┘
   │
   ├── (Select Lead Card from #leads-list)
   │      └── {Update Dossier Pane: Mandate Details, Sponsor Hook, Pitch Tabs}
   │
   ├── [Strike Action Drawer]
   │      ├── (Click "Search Buyer on LinkedIn") ──> [External LinkedIn Search Tab]
   │      ├── (Inspect NLI Leverage & Margin Shield) [PRO Badge Preview Modal]
   │      │      └── (Click "Unlock Pro Radar") ──> [Stripe Payment Link / Modal]
   │      │
   │      └── (Click "⚡ Fire & Track Deal")
   │             ├── {Copy InMail pitch to clipboard}
   │             ├── {Deep-link Economic Buyer LinkedIn in background tab}
   │             ├── {POST /api/pipeline/update-stage: stage='dispatched'}
   │             └── {In-situ Tactile Toast: "Deal Added to Pipeline"} ───────────────┐
   │                                                                                  │
   ▼                                                                                  ▼
[4. Deal Pipeline: /pipeline] <───────────────────────────────────────────────────────┘
   │
   ├── [Column: Dispatched] ──> (Drag or Click "Advance") ──> [Column: Interviewing]
   │      └── {Optimistic DOM Move + Background POST /api/pipeline/update-stage}
   │
   └── [Column: Interviewing] ──> (Click "Log Outcome")
          │
          ├── (Select Outcome: WON)
          │      └── [Inline Won Drawer: Enter Winning Day Rate (e.g. €1,100)]
          │             └── {POST /api/pipeline/update-stage: stage='won', actual_rate=1100}
          │             └── {Feedback Controller: Boost candidate target_day_rate_eur}
          │             └── {Play Victory Arpeggio + In-situ Toast}
          │
          └── (Select Outcome: GHOSTED / UNRESPONSIVE)
                 └── {POST /api/pipeline/update-stage: stage='ghosted'}
                 └── {Feedback Controller: +1 Ghost Strike; Quarantine if >=3}
                 └── {In-situ Toast: "Employer Flagged in Ghost Registry"}
```

---

### 3.3 Identified Rabbit Holes & Architectural Hazards

1. **Hazard 1: Building Full OAuth2 / Session Multi-Tenancy**
   - *Risk*: Implementing Google/GitHub OAuth, cookie rotation, JWT claims, and password resets will consume 100% of the 2-week cycle.
   - *Resolution*: Strictly preserve single-player terminal architecture using `user_id` routing (`/?user_id=...`). Defer enterprise authentication to Wave 4.
2. **Hazard 2: Scraper Sprawl (Adding 20 New Regional Connectors)**
   - *Risk*: Writing new scrapers introduces flaky HTML parsing, network blocks, and unvalidated data.
   - *Resolution*: Maintain the existing 6 verified connectors (Adzuna, Jobup, SwissDev, Free-Work, RemoteOK, WWR). Zero new connectors this cycle.
3. **Hazard 3: Complex Stripe Webhook & Invoicing Backend**
   - *Risk*: Implementing Stripe Webhook listeners, customer portal sync, and dunning management before validating Willingness-to-Pay.
   - *Resolution*: Implement a sleek Pro Feature Gating preview modal linking directly to a hosted Stripe Payment Link or concierge intake.
4. **Hazard 4: SQLite Database Connection Contention**
   - *Risk*: Heavy WAL pragma connection refactoring risking lockups.
   - *Resolution*: Maintain standard connection context managers with 30-second busy timeouts.

---

### 3.4 Strict Non-Negotiable No-Gos (Explicit Out-of-Scope)

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                   STRICT NON-NEGOTIABLE NO-GOS                                  │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ ❌ NO Automated Headless LinkedIn Bots or Auto-Apply Spammers (Human-in-the-loop clipboard only)│
│ ❌ NO Enterprise Multi-User RBAC or Team Permission Hierarchies (Single-player sovereign tool)  │
│ ❌ NO Scraper Connector Expansions (Freeze at 6 verified connectors)                            │
│ ❌ NO Server-Side Stripe Subscription State Machine (Visual Pro Gate + Payment Link only)       │
│ ❌ NO Native iOS / Android Mobile Applications (Mobile responsive web snap-scrolling only)      │
│ ❌ NO Third-Party CRM Integrations (Salesforce, HubSpot, Bullhorn sync deferred)                │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 3.5 Cagan 4-Risk & Strategic Moat Gate

- **Value Risk & Customer Evidence**: Retired via direct observed pain and interview evidence from elite freelancers seeking closed-loop contract velocity. Primary desired outcome: TTV < 60s with 1-click dispatch.
- **Business Viability Risk**: Pricing tier anchored to Stripe Pro link (€49/mo) with zero legal or platform liability (human-in-the-loop clipboard execution).
- **DHM & 7 Powers Strategic Moat**: Defensible switching costs via personalized historical deal intelligence, closed-loop rate elevation, and candidate DNA calibration.
- **Circuit Breaker & Scope-Hammering**: Hard-stop date at 2-week cycle end with Hill Chart midpoint check. Scope-hammering protocol: drop multi-touch cadence previews before compromising core 1-click strike velocity.

---

## 4. CANONICAL SDD WALKING SKELETON SPECIFICATION

### 4.1 Data Schema Mutations (SQLite)

#### 1. Add `telemetry_events` Table in `src/storage/database.py`
```sql
CREATE TABLE IF NOT EXISTS telemetry_events (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    event_name TEXT NOT NULL,
    user_id TEXT,
    properties TEXT, -- JSON object
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_telemetry_event ON telemetry_events(event_name);
CREATE INDEX IF NOT EXISTS idx_telemetry_user ON telemetry_events(user_id);
CREATE INDEX IF NOT EXISTS idx_telemetry_time ON telemetry_events(timestamp);
```

#### 2. Python Migration & Database Methods in `src/storage/database.py`
```python
def record_telemetry_event(
    self,
    event_name: str,
    user_id: str | None = None,
    properties: dict[str, Any] | None = None,
) -> int:
    """Persist an auditable client or server telemetry event."""
    props_json = json.dumps(properties or {}, default=str)
    with self._get_connection() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO telemetry_events (event_name, user_id, properties, timestamp)
            VALUES (?, ?, ?, CURRENT_TIMESTAMP)
            """,
            (event_name, user_id, props_json),
        )
        return cur.lastrowid

def get_telemetry_events(
    self,
    event_name: str | None = None,
    user_id: str | None = None,
    limit: int = 100,
) -> list[dict[str, Any]]:
    """Retrieve logged telemetry events for cohort inspection."""
    with self._get_connection() as conn:
        query = "SELECT id, event_name, user_id, properties, timestamp FROM telemetry_events WHERE 1=1"
        params = []
        if event_name:
            query += " AND event_name = ?"
            params.append(event_name)
        if user_id:
            query += " AND user_id = ?"
            params.append(user_id)
        query += " ORDER BY id DESC LIMIT ?"
        params.append(limit)
        cur = conn.execute(query, params)
        rows = cur.fetchall()
        return [
            {
                "id": r["id"],
                "event_name": r["event_name"],
                "user_id": r["user_id"],
                "properties": json.loads(r["properties"]) if r["properties"] else {},
                "timestamp": str(r["timestamp"]),
            }
            for r in rows
        ]

def get_cohort_telemetry(self, event_name: str, since_days: int = 7) -> list[dict[str, Any]]:
    """Retrieve cohort telemetry events occurring within the specified window."""
    with self._get_connection() as conn:
        cur = conn.execute(
            """
            SELECT id, event_name, user_id, properties, timestamp
            FROM telemetry_events
            WHERE event_name = ?
              AND timestamp >= datetime('now', '-' || ? || ' days')
            ORDER BY id ASC
            """,
            (event_name, since_days),
        )
        return [
            {
                "id": r["id"],
                "event_name": r["event_name"],
                "user_id": r["user_id"],
                "properties": json.loads(r["properties"]) if r["properties"] else {},
                "timestamp": str(r["timestamp"]),
            }
            for r in cur.fetchall()
        ]
```

---

### 4.2 API Contracts

#### 1. `POST /api/profile/upload-text` (Universal DNA Intake)
- **Purpose**: Ingest pasted LinkedIn bio, CV markdown, or headline text, extract structured DNA, save profile, run gap scout, and return calibrated matches.
- **Request Headers**: `Content-Type: application/json`
- **Request Body**:
  ```json
  {
    "text": "Senior GenAI Delivery Director with 12+ years in financial services architecture. Tech: Python, LLMOps, LangChain, AWS, RAG, Databricks. Looking for €1,200/day B2B contracts in DACH or UK remote.",
    "user_id": "optional-custom-slug"
  }
  ```
- **Response Schema (`200 OK`)**:
  ```json
  {
    "status": "ok",
    "user_id": "genai-delivery-director",
    "name": "Candidate Profile",
    "headline": "Senior GenAI Delivery Director",
    "target_day_rate_eur": 1200.0,
    "top_matches": [
      {
        "posting_id": "lead-swiss-01",
        "title": "Principal GenAI Architect",
        "company": "UBS AG",
        "location": "Zurich / Remote",
        "fit_score": 94,
        "daily_rate_eur": 1400.0,
        "rate_display": "€1,400/d",
        "hook": "UBS is deploying enterprise LLM workflows...",
        "badge": "Immediate Strike"
      }
    ],
    "market_scout": {
      "gaps_scouted": 2,
      "regional_alerts": ["switzerland", "europe_uk"]
    }
  }
  ```
- **Error Codes**:
  - `400 Bad Request`: Payload missing or `len(text.strip()) < 30`.

---

#### 2. `POST /api/telemetry` (Persistent Telemetry Harmonization)
- **Purpose**: Record client-side onboarding and deal velocity events with full schema tolerance and SQLite persistence.
- **Request Headers**: `Content-Type: application/json`
- **Tolerant Payload Schema**:
  ```json
  {
    "event_name": "aha_moment_reached",
    "user_id": "candidate-01",
    "properties": {
      "posting_id": "lead-swiss-01",
      "action_type": "pitch_copied",
      "elapsed_ms": 14200,
      "fit_score": 94
    },
    "timestamp": "2026-11-29T02:00:00Z"
  }
  ```
- **Server Normalization Logic**:
  `event_name = str(payload.get("event_name") or payload.get("event") or payload.get("eventName") or "unknown")`
- **Response Schema (`200 OK`)**:
  ```json
  {
    "status": "recorded",
    "event_id": 42,
    "event_name": "aha_moment_reached"
  }
  ```

---

#### 3. `POST /api/scan` (Async Offloaded Autonomous Scan)
- **Purpose**: Trigger radar sync scan across all connectors without blocking the ASGI event loop.
- **Request Query**: `?dry_run=true|false`
- **Implementation**:
  ```python
  @app.post("/api/scan")
  async def api_trigger_scan(dry_run: bool = True):
      import asyncio
      orchestrator = RadarOrchestrator()
      # Offload synchronous network I/O from asyncio event loop
      report = await asyncio.to_thread(orchestrator.run_sync, dry_run=dry_run)
      return {"status": "completed", "report": report.model_dump()}
  ```
- **Response Schema (`200 OK`)**:
  ```json
  {
    "status": "completed",
    "report": {
      "run_id": "sync_20261129_0200",
      "total_fetched": 45,
      "tier_a_count": 8,
      "tier_b_count": 14,
      "status": "success"
    }
  }
  ```

---

#### 4. `POST /api/pipeline/update-stage` (Tactile Deal State Progression)
- **Purpose**: Transition deals between Kanban stages (`discovered`, `shortlisted`, `dispatched`, `interviewing`, `won`, `ghosted`, `rejected_rate_low`, `rejected_bad_fit`), update candidate rate floors, and flag ghost employers.
- **Request Body**:
  ```json
  {
    "user_id": "candidate-01",
    "posting_id": "lead-swiss-01",
    "stage": "won",
    "actual_rate_eur": 1250.0,
    "notes": "Direct retainer signed with VP Eng",
    "feedback_reason": null
  }
  ```
- **Response Schema (`200 OK`)**:
  ```json
  {
    "status": "success",
    "user_id": "candidate-01",
    "posting_id": "lead-swiss-01",
    "stage": "won",
    "actions_taken": [
      "Recorded won contract at UBS AG (€1250/d)",
      "Elevated candidate target rate to €1250/d"
    ]
  }
  ```

---

### 4.3 UI & Craft Architecture

#### 1. Fatal Jinja2 Filter Fix in `src/ui/app.py`
Replace:
```python
def to_json_safe(val):
    return json.dumps(val, default=str)
```
With:
```python
import markupsafe

def to_json_safe(val):
    """Safely serialize JSON without escaping quotes in HTML script contexts."""
    return markupsafe.Markup(json.dumps(val, default=str))

templates.env.filters["tojson_safe"] = to_json_safe
```
*Effect*: Prevents browser autoescape from replacing `"` with `&#34;`, completely resolving the fatal `SyntaxError: Unexpected token '&'` across all modern browsers.

---

#### 2. Tactile Toast Notification System in `src/ui/templates/pipeline.html`
Replace `alert()` with an in-situ notification banner:
```html
<div id="tactile-toast" class="fixed bottom-6 right-6 z-50 pointer-events-none transition-all duration-300 opacity-0 translate-y-2 flex items-center gap-3 px-4 py-3 rounded-xs border shadow-lg bg-light-surface-container-lowest border-light-outline-variant font-mono text-xs text-light-on-surface">
  <span id="toast-icon" class="material-symbols-outlined text-[18px] text-light-primary">check_circle</span>
  <span id="toast-message">Action confirmed</span>
</div>

<script>
function showTactileToast(message, isError = false) {
  const toast = document.getElementById('tactile-toast');
  const msgEl = document.getElementById('toast-message');
  const iconEl = document.getElementById('toast-icon');
  if (!toast || !msgEl) return;

  msgEl.textContent = message;
  iconEl.textContent = isError ? 'error' : 'check_circle';
  iconEl.className = isError 
    ? 'material-symbols-outlined text-[18px] text-red-600' 
    : 'material-symbols-outlined text-[18px] text-light-primary';
  
  toast.classList.remove('opacity-0', 'translate-y-2', 'pointer-events-none');
  toast.classList.add('opacity-100', 'translate-y-0', 'pointer-events-auto');
  
  setTimeout(() => {
    toast.classList.remove('opacity-100', 'translate-y-0', 'pointer-events-auto');
    toast.classList.add('opacity-0', 'translate-y-2', 'pointer-events-none');
  }, 3200);
}
</script>
```

---

#### 3. Inline Won Rate Slide-Over Modal in `src/ui/templates/pipeline.html`
Replace `window.prompt()` with an accessible inline modal:
```html
<div id="log-won-modal" class="fixed inset-0 z-50 flex items-center justify-center bg-black/50 backdrop-blur-xs p-4 hidden">
  <div class="bg-light-surface-container-lowest border border-light-outline-variant rounded-sm max-w-md w-full p-6 shadow-2xl flex flex-col gap-4">
    <div class="flex items-center justify-between border-b border-light-outline-variant pb-3">
      <div class="flex items-center gap-2">
        <span class="material-symbols-outlined text-emerald-700">verified</span>
        <h3 class="font-headline font-bold text-sm">Log Signed Retainer</h3>
      </div>
      <button onclick="closeLogWonModal()" class="material-symbols-outlined text-light-on-surface-variant hover:text-light-on-surface">close</button>
    </div>
    <div class="flex flex-col gap-3 font-mono text-xs">
      <label for="won-rate-input" class="text-light-on-surface-variant">Confirmed B2B Daily Rate (€/day):</label>
      <input type="number" id="won-rate-input" class="border border-light-outline-variant rounded-xs p-2.5 bg-light-surface font-bold text-sm" step="50" min="300" max="5000">
      <p class="text-[11px] text-light-on-surface-variant">Logging this rate will automatically elevate your baseline radar threshold.</p>
    </div>
    <div class="flex justify-end gap-2 pt-2 border-t border-light-outline-variant">
      <button onclick="closeLogWonModal()" class="px-3 py-1.5 font-mono text-xs border border-light-outline-variant rounded-xs">Cancel</button>
      <button id="btn-confirm-won" class="px-4 py-1.5 font-mono text-xs bg-emerald-700 text-white font-bold rounded-xs hover:bg-emerald-800">Confirm &amp; Record</button>
    </div>
  </div>
</div>
```

---

#### 4. Mobile Responsive Kanban Horizontal Snap-Scroll
In `src/ui/templates/pipeline.html:117`, replace vertical stacking:
```html
<!-- OLD: Causes >3,000px vertical stack on mobile -->
<div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-5 gap-4 items-start">
```
With tactile horizontal snap-scrolling:
```html
<!-- NEW: Clean horizontal snap-scrolling on mobile & tablet, 5-column grid on desktop -->
<div class="flex lg:grid lg:grid-cols-5 gap-4 items-start overflow-x-auto snap-x snap-mandatory pb-4 scrollbar-thin">
```
And add column styling:
```html
<section class="flex flex-col bg-light-surface-container-low/70 border border-light-outline-variant rounded-sm overflow-hidden min-h-[550px] min-w-[280px] w-[85vw] sm:w-[320px] lg:w-auto snap-center shrink-0 lg:shrink">
```

---

## 5. FIVE DISCRETE VERTICAL IMPLEMENTATION SLICES

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                             5 DISCRETE IMPLEMENTATION SLICES                                    │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Slice 1: Operational Integrity & Telemetry Contract Harmonization (P0)                          │
│ Slice 2: Universal DNA Intake & Zero-Dead-End Onboarding                                         │
│ Slice 3: Tactical Strike Terminal & Economic Buyer Bridge                                       │
│ Slice 4: Tactical Kanban Velocity & Interaction Craft                                           │
│ Slice 5: Closed-Loop Feedback Reinforcement & Vanity Eradication                                │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### Slice 1: Operational Integrity & Telemetry Contract Harmonization (P0)

#### 1. Objective
Eliminate the production JavaScript crash on load, prevent ASGI event loop freezing during scans, harmonize client/server telemetry naming, and implement persistent SQLite event storage to resolve `MT-002`.

#### 2. Exact Files to Modify / Create
- `src/ui/app.py` (Lines 36-39, 167-175, 587-593)
- `src/storage/database.py` (Add `telemetry_events` table and persistence methods)
- `tests/test_storage.py` (Add tests for telemetry insertion and query)
- `tests/test_ui.py` (Add test for `/api/telemetry` persistence and scan offloading)

#### 3. Concrete Code & Interface Changes
1. **Fix Jinja2 Safe Serialization**: Wrap `json.dumps` with `markupsafe.Markup` in `src/ui/app.py:36-39`.
2. **Harmonize Event Naming**: Update `src/ui/app.py:170` to parse:
   ```python
   event_name = str(payload.get("event_name") or payload.get("event") or payload.get("eventName") or "unknown")
   ```
3. **Persist Telemetry to SQLite**: Call `db.record_telemetry_event(event_name=event_name, user_id=user_id, properties=props)` inside `api_record_telemetry`.
4. **Async Scan Offload**: Update `src/ui/app.py:587` to execute `await asyncio.to_thread(orchestrator.run_sync, dry_run=dry_run)`.

#### 4. Test-Driven Acceptance Criteria
- [ ] `test_dashboard_rendered_js_syntax`: Fetch `GET /` and verify that `activeProfileData = {` does not contain `&#34;`.
- [ ] `test_telemetry_persistence`: POST to `/api/telemetry` with `{ "event_name": "onboarding_started", "user_id": "test_user" }`; query SQLite `telemetry_events` table and assert record exists with accurate timestamp and properties.
- [ ] `test_api_scan_async_nonblocking`: Verify `POST /api/scan?dry_run=true` returns within timeout without locking concurrent GET requests.

#### 5. Verification Commands
```bash
py -m pytest tests/test_storage.py tests/test_ui.py -k "telemetry or scan or dashboard"
```

---

### Slice 2: Universal DNA Intake & Zero-Dead-End Onboarding

#### 1. Objective
Connect Option B in the Onboarding Gateway to a genuine text intake route, eradicate the hardcoded `alaa-roucadi` fallback, implement the missing `/api/profile/upload-text` endpoint, and provide actionable empty states.

#### 2. Exact Files to Modify / Create
- `src/ui/app.py` (Implement `@app.post("/api/profile/upload-text")`)
- `src/ui/templates/index.html` (Lines 2149-2178, lines 652-704 empty state, line 1130 empty state)
- `tests/test_ui.py` (Add test for `/api/profile/upload-text` and Option B dynamic matching)

#### 3. Concrete Code & Interface Changes
1. **Implement `/api/profile/upload-text` in `src/ui/app.py`**:
   ```python
   @app.post("/api/profile/upload-text")
   async def api_upload_cv_text(payload: dict[str, Any] = Body(...)):
       raw_text = str(payload.get("text") or "").strip()
       user_id = payload.get("user_id")
       if not raw_text or len(raw_text) < 30:
           raise HTTPException(status_code=400, detail="Text too short to extract candidate DNA.")
       
       parser = CVParser()
       profile = parser.parse_profile(raw_text, user_id=user_id)
       db = Database()
       db.save_user_profile(profile)
       
       from src.pipeline.market_scout import AutonomousMarketScout
       scout = AutonomousMarketScout(db=db)
       scout_result = scout.detect_and_scout_gaps(profile)
       
       # Retrieve top dynamic matches for this candidate
       leads = db.get_user_leads(user_id=profile.user_id, limit=3)
       matches = [
           {
               "posting_id": l["posting_id"],
               "title": l["title"],
               "company": l["company"],
               "location": l.get("region", "Global"),
               "fit_score": l.get("fit_score", 85),
               "daily_rate_eur": l.get("daily_rate_eur") or 850.0,
               "rate": f"€{l.get('daily_rate_eur', 850):,.0f}/d" if l.get("daily_rate_eur") else "Negotiable",
               "hook": l.get("pitch_pack", {}).get("inmail_hook") or l.get("outreach_hook", ""),
               "badge": l.get("leverage", {}).get("urgency_badge", "Active Mandate"),
           }
           for l in leads
       ]
       
       return {
           "status": "ok",
           "user_id": profile.user_id,
           "name": profile.name,
           "headline": profile.headline,
           "profile": profile.model_dump(),
           "matches": matches,
           "market_scout": scout_result,
       }
   ```
2. **Wire Option B in `src/ui/templates/index.html`**:
   Update `submitGatewayCustomText()`:
   - Call `fetch('/api/profile/upload-text', { method: 'POST', body: JSON.stringify({ text: rawText }) })`.
   - On success, populate `ARCHETYPE_MATCHES[data.user_id] = data.matches`.
   - Render matches using `renderGatewayMatches(data.user_id)`.
   - Update `activeUserId = data.user_id`.
   - Update gate title to `"Top Matched Contracts · " + data.headline`.
3. **Actionable Empty States**:
   - In `index.html:703`, add `{% else %}` block when `leads` is empty:
     ```html
     <div class="p-8 border border-dashed border-light-outline-variant rounded-sm flex flex-col items-center justify-center text-center gap-3 bg-light-surface-container-lowest">
       <span class="material-symbols-outlined text-[32px] text-light-on-surface-variant">filter_alt_off</span>
       <h4 class="font-headline font-bold text-sm">No mandates match your active filter</h4>
       <p class="font-body text-xs text-light-on-surface-variant max-w-xs">Try resetting your rate or region filters, or trigger an autonomous scout scan.</p>
       <div class="flex gap-2">
         <button onclick="resetFilters()" class="font-mono text-xs px-3 py-1.5 border border-light-outline-variant rounded-xs">Reset Filters</button>
         <button onclick="triggerScanModal()" class="font-mono text-xs px-3 py-1.5 bg-light-primary text-white rounded-xs">Run Live Scout</button>
       </div>
     </div>
     ```

#### 4. Test-Driven Acceptance Criteria
- [ ] `test_upload_cv_text_endpoint`: POST text payload with valid credentials; assert status 200, profile persisted, and `matches` list returned with valid `fit_score`.
- [ ] `test_upload_cv_text_too_short`: POST text `<30` chars; assert status 400.
- [ ] `test_empty_state_rendered_on_empty_filter`: Query dashboard with impossible rate (`?target_rate=99999`); verify actionable empty state elements exist.

#### 5. Verification Commands
```bash
py -m pytest tests/test_ui.py -k "upload_cv_text or empty_state"
```

---

### Slice 3: Tactical Strike Terminal & Economic Buyer Bridge

#### 1. Objective
Equip senior contractors with immediate deal closing velocity: add a 1-click *"⚡ Fire & Track Deal"* button in the Cockpit Strike Drawer, link directly to Economic Buyer LinkedIn queries, fire `aha_moment_reached` telemetry, and embed visual Pro Gating previews.

#### 2. Exact Files to Modify / Create
- `src/ui/templates/index.html` (Lines 980-990, 2895-2926)
- `tests/test_ui.py` (Add tests for strike button affordances and Pro badge previews)

#### 3. Concrete Code & Interface Changes
1. **Add "⚡ Fire & Track Deal" Button in `index.html:980`**:
   ```html
   <button id="btn-fire-and-track" onclick="fireAndTrackDeal()" type="button" title="Copy Strike pitch, open Economic Buyer, and dispatch to Pipeline" class="inline-flex items-center gap-gutter-xs px-gutter-md py-gutter-xs rounded-sm bg-light-primary text-light-on-primary border border-light-primary hover:bg-light-primary/90 transition-colors font-mono text-label-sm font-bold shadow-xs">
     <span class="material-symbols-outlined text-[15px]">bolt</span>
     <span id="fire-track-label">⚡ Fire &amp; Track Deal</span>
   </button>
   ```
2. **Implement `fireAndTrackDeal()` in `index.html`**:
   ```javascript
   window.fireAndTrackDeal = async function () {
     if (!activeLeadId) return;
     copyCurrentPitch();
     
     // 1. Deep-link Economic Buyer LinkedIn X-Ray in background tab
     if (activeLeadData && activeLeadData.decision_maker && activeLeadData.decision_maker.linkedin_xray_query) {
       const query = encodeURIComponent(activeLeadData.decision_maker.linkedin_xray_query);
       window.open(`https://www.google.com/search?q=${query}`, '_blank');
     } else if (activeLeadData && activeLeadData.company) {
       const query = encodeURIComponent(`site:linkedin.com/in/ "${activeLeadData.company}" ("VP Engineering" OR "Director" OR "Head of Delivery")`);
       window.open(`https://www.google.com/search?q=${query}`, '_blank');
     }
     
     // 2. Dispatch to Pipeline Stage: Dispatched
     try {
       await fetch('/api/pipeline/update-stage', {
         method: 'POST',
         headers: { 'Content-Type': 'application/json' },
         body: JSON.stringify({
           user_id: activeUserId,
           posting_id: activeLeadId,
           stage: 'dispatched',
           notes: 'Dispatched via 1-Click Cockpit Strike'
         })
       });
       showTactileToast("⚡ Pitch Copied & Deal Dispatched to Pipeline!");
       telemetry.track('deal_dispatched', {
         posting_id: activeLeadId,
         user_id: activeUserId,
         timestamp: new Date().toISOString()
       });
     } catch (err) {
       console.error("Deal dispatch error:", err);
     }
   };
   ```
3. **Emit `aha_moment_reached` on Pitch Copy**:
   Update `copyCurrentPitch()` in `index.html:2895` to call:
   ```javascript
   telemetry.track('aha_moment_reached', {
     posting_id: activeLeadId,
     user_id: activeUserId,
     action_type: 'pitch_copied',
     fit_score: activeLeadData ? activeLeadData.fit_score : 80,
     daily_rate_eur: activeLeadData ? activeLeadData.daily_rate_eur : 750
   });
   ```
4. **Pro Gating Preview Layer**:
   Add subtle `[PRO]` badges to the 3-Touch Follow-up Cadences (Touch 2 Day 3 Teardown and Touch 3 Day 7 Agency Shield) and Agency Margin Shield sliders. Clicking them triggers a modal:
   *"Unlock Sovereign Contractor Pro (€79/mo) · Autonomous Radar Alerts + Agency Margin Defense"* with a direct Stripe Payment Link / Concierge Waitlist button.

#### 4. Test-Driven Acceptance Criteria
- [ ] `test_fire_and_track_button_present`: Verify `btn-fire-and-track` is rendered in `#main-cockpit` dossier masthead.
- [ ] `test_pro_badge_preview_modal`: Verify Pro gating modal markup exists and contains Stripe / Waitlist CTA.

#### 5. Verification Commands
```bash
py -m pytest tests/test_ui.py -k "fire_and_track or pro_gating"
```

---

### Slice 4: Tactical Kanban Velocity & Interaction Craft

#### 1. Objective
Eliminate disruptive browser dialogs (`alert()`, `prompt()`) and white-flash page reloads in `/pipeline`, replace vertical stacking with mobile horizontal snap-scrolling, fix hardcoded user IDs, and harmonize design tokens with the drafting paper aesthetic.

#### 2. Exact Files to Modify / Create
- `src/ui/templates/pipeline.html` (Lines 117, 165-281, 310, 342-388)
- `tests/test_ui.py` (Add test verifying zero `alert(` and zero `prompt(` in `pipeline.html`)

#### 3. Concrete Code & Interface Changes
1. **Banish `alert()` and `prompt()`**:
   - Delete all calls to `window.alert()`, `window.prompt()`, and `window.location.reload()`.
   - Wire `advanceStage(postingId, nextStage)` to perform an **optimistic DOM transfer**: move the card element to the target column immediately, then send `POST /api/pipeline/update-stage`. On failure, revert position and show toast error.
2. **Implement Inline Rate Confirmation**:
   - Replace `promptLogWon()` with opening `#log-won-modal`.
   - Clicking *"Confirm & Record"* sends `POST /api/pipeline/update-stage` with `stage: 'won'` and `actual_rate_eur`, moving the card to *Won Retainers* with an animated emerald border pulse.
3. **Mobile Snap-Scrolling**:
   - Replace line 117 with `flex lg:grid lg:grid-cols-5 gap-4 overflow-x-auto snap-x snap-mandatory pb-4`.
   - Update column containers to `min-w-[280px] w-[85vw] sm:w-[320px] lg:w-auto snap-center shrink-0 lg:shrink`.
4. **Repair Hardcoded Fallbacks & Design Tokens**:
   - Change line 310: `<a href="/?user_id={{ active_user_id }}">` (eradicating `alaa-roucadi`).
   - Harmonize typography: use `Faustina` for headlines, `Poppins` for body, and `Red Hat Mono` for numbers and rates.

#### 4. Test-Driven Acceptance Criteria
- [ ] `test_pipeline_no_browser_dialogs`: Inspect `src/ui/templates/pipeline.html` source text; assert zero occurrences of `alert(` and zero occurrences of `prompt(`.
- [ ] `test_pipeline_no_hardcoded_user`: Verify `pipeline.html` references `{{ active_user_id }}` and does not hardcode `user_id=alaa-roucadi`.
- [ ] `test_pipeline_mobile_snap_classes`: Verify `overflow-x-auto snap-x` classes are present on the Kanban container.

#### 5. Verification Commands
```bash
py -m pytest tests/test_ui.py -k "pipeline"
```

---

### Slice 5: Closed-Loop Feedback Reinforcement & Vanity Eradication

#### 1. Objective
Connect Kanban outcome logging directly to candidate profile rate elevation and ghost employer quarantining, ensure feedback state is properly persisted and tenant-scoped, and replace speculative €2.5M pipeline sums with audited deal flow metrics.

#### 2. Exact Files to Modify / Create
- `src/pipeline/feedback_loop.py` (Enhance registry persistence and tenant scoping)
- `src/storage/database.py` (Lines 537-541 `get_stats`)
- `tests/test_stage5_deal_engine.py` (Verify rate elevation, ghost strikes, and audited deal flow)

#### 3. Concrete Code & Interface Changes
1. **Dynamic Rate Floor Elevation & Ghost Shield in `feedback_loop.py`**:
   - When stage is `won` and `actual_rate_eur > profile.target_day_rate_eur`, update profile rate floor in SQLite.
   - When stage is `ghosted`, increment ghost count for the company or agency. When `curr_count >= 3`, register exclusion rule in Gater and flag on subsequent lead cards.
2. **Tenant Scoping for Feedback**:
   - Structure `user_feedback_registry.json` or persist feedback rows directly in SQLite with `user_id` scoping so one contractor's rejected rate does not penalize other candidates.
3. **Eradicate Vanity Metric in `src/storage/database.py:537-541`**:
   Replace:
   ```python
   # OLD: Speculative €2.5M calculation multiplying all leads by 110 days
   pipeline_sum = conn.execute(
       "SELECT SUM(COALESCE(daily_rate_eur, 750) * 110) FROM contract_leads WHERE status != 'archived' AND is_high_yield = 1"
   ).fetchone()[0]
   ```
   With:
   ```python
   # NEW: Audited Active Deal Flow (contracts actually in shortlisted, dispatched, or won)
   audited_sum = conn.execute(
       """
       SELECT SUM(COALESCE(i.actual_rate_eur, l.daily_rate_eur, 750) * 110)
       FROM user_lead_interactions i
       JOIN contract_leads l ON i.posting_id = l.posting_id
       WHERE i.status IN ('shortlisted', 'dispatched', 'interviewing', 'won')
       """
   ).fetchone()[0]
   audited_deal_flow = round(audited_sum, 0) if audited_sum else 0
   ```
   Expose `audited_deal_flow` and `weekly_dispatch_count` in stats.

#### 4. Test-Driven Acceptance Criteria
- [ ] `test_feedback_rate_elevation`: Process `won` deal with €1,300/day for candidate with €900/day baseline; assert profile `target_day_rate_eur` is updated to €1,300.
- [ ] `test_feedback_ghost_quarantine`: Process 3 `ghosted` events for `"GhostRecruiting Ltd"`; assert pattern is registered in Gater exclusion catalog.
- [ ] `test_audited_deal_flow_stats`: Verify `get_stats()` calculates deal flow only from active interaction pipeline rows.

#### 5. Verification Commands
```bash
py -m pytest tests/test_stage5_deal_engine.py -k "feedback or deal_flow"
```

---

## 6. INNOVATION ACCOUNTING & PRE-REGISTERED FALSIFICATION GATES

### 6.1 Experiment Card EXP-001

```
┌─────────────────────────────────────────────────────────────────────────────────────────────────┐
│                                    EXPERIMENT CARD: EXP-001                                     │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Hypothesis: Senior tech/AI contractors will achieve immediate activation and dispatch strike    │
│ pitches to Economic Buyers if provided real DNA calibration and 1-click InMail generation.      │
├─────────────────────────────────────────────────────────────────────────────────────────────────┤
│ Target Cohort          │ N = 30 verified senior independent tech/AI consultants (€700+/day).    │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ Primary Metric         │ Cohort Strike Activation Rate (% dispatching >= 2 pitches in 7 days).  │
│                        │ Baseline: 0.0%  ·  Validation Target: >= 25.0% (8+ of 30 contractors). │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ Secondary Metric       │ Strike-to-Interview Conversion Rate (Target >= 15.0%).                 │
├────────────────────────┼────────────────────────────────────────────────────────────────────────┤
│ Tertiary Metric        │ Willingness-to-Pay (WTP) Pro Radar Click-Through (Target >= 10.0%).    │
└─────────────────────────────────────────────────────────────────────────────────────────────────┘
```

---

### 6.2 Banned Vanity Metrics vs. Required Actionable Metrics

```
┌──────────────────────────────────────────────┬──────────────────────────────────────────────────┐
│ ❌ BANNED VANITY METRICS (Strictly Excluded) │ ✅ REQUIRED ACTIONABLE METRICS (Audited)         │
├──────────────────────────────────────────────┼──────────────────────────────────────────────────┤
│ Speculative €2.5M "Gross Pipeline Value"     │ Audited Active Deal Flow (Stage >= Dispatched)   │
│ Total Raw Postings Scraped / Ingested        │ Cohort Strike Activation Rate (Dispatched >= 2)  │
│ Pageviews / Impressions on `/` Cockpit       │ Time-to-Aha ($T_{\text{Aha}} \le 30$ seconds)    │
│ Registered User Profile Counts               │ Ghost Strike Elimination Rate                    │
│ Unsent Strike InMails Generated              │ Verified Interview Callback Conversion Rate      │
└──────────────────────────────────────────────┴──────────────────────────────────────────────────┘
```

---

### 6.3 Unambiguous Falsification Thresholds (Kill Gate) & Pivot Action

> **🚨 THE PRE-REGISTERED FALSIFICATION GATE**:  
> **If fewer than 20.0% of onboarded contractors dispatch at least 2 strike proposals within 7 days of calibration, OR if the reported interview callback rate across all logged strikes is less than 5.0%, the Autonomous Strike Hypothesis is formally FALSIFIED.**

- **Prescribed Pivot Action**:  
  Execute the **Hiring-Manager-Intelligence Pivot**:
  1. Strip all generative LLM pitch writing from the user experience.
  2. Pivot 100% of engineering resources to direct executive contact enrichment (verifying direct corporate email addresses, direct phone extensions, and organizational reporting hierarchy of hiring VPs).

---

## 7. VERIFICATION & RELEASE PROTOCOL (gSTACK STANDARDS)

### 7.1 Pre-Merge Testing Matrix

```
┌─────────────────────────┬────────────────────────────────────────────┬──────────────────────────┐
│ Verification Area       │ Test Command / Method                      │ Expected Release Gate    │
├─────────────────────────┼────────────────────────────────────────────┼──────────────────────────┤
│ Hermetic Test Suite     │ `py -m pytest`                             │ 98+ Passing · 0 Failures │
├─────────────────────────┼────────────────────────────────────────────┼──────────────────────────┤
│ HTML / JS Syntax Gate   │ Headless browser load test on `/`          │ 0 `SyntaxError` throws   │
├─────────────────────────┼────────────────────────────────────────────┼──────────────────────────┤
│ Telemetry SQLite Audit  │ Query `SELECT COUNT(*) FROM telemetry_events`│ > 0 rows persisted     │
├─────────────────────────┼────────────────────────────────────────────┼──────────────────────────┤
│ DNA Route Contract      │ `POST /api/profile/upload-text`            │ HTTP 200 · Scored Leads  │
├─────────────────────────┼────────────────────────────────────────────┼──────────────────────────┤
│ UI Craft Verification   │ Grep `alert(` and `prompt(` in templates   │ 0 Occurrences found      │
├─────────────────────────┼────────────────────────────────────────────┼──────────────────────────┤
│ Async Scan Non-Blocking │ Concurrent request test during scan        │ Zero event loop freezing │
└─────────────────────────┴────────────────────────────────────────────┴──────────────────────────┘
```

---

### 7.2 Regression Prevention Checklist
- [ ] Ensure all 17 existing test modules in `tests/` pass with zero modifications to legacy connector logic.
- [ ] Verify that existing demo profiles (`alaa-roucadi`, `sophie-mercier`, `marcus-vance`) remain functional and accessible via `/?user_id=...`.
- [ ] Confirm SQLite WAL mode and schema migration idempotency: database must upgrade seamlessly without dropping tables.
- [ ] Confirm no `.env`, API keys, or raw bearer credentials are added to version control.

---

### 7.3 Immediate Next Steps for Coding Agents

1. **Sprint Kickoff**: Coding Agent initiates **Slice 1 (Operational Integrity & Telemetry Contract Harmonization)**.
2. **Execute Slice 1**: Fix `to_json_safe` in `src/ui/app.py`, unblock `api_trigger_scan`, create `telemetry_events` table in `database.py`, and verify with `pytest`.
3. **Execute Slice 2**: Implement `/api/profile/upload-text` in `src/ui/app.py`, wire Option B in `index.html`, and add actionable empty states.
4. **Execute Slice 3**: Add *"⚡ Fire & Track Deal"* in `index.html`, connect LinkedIn search, emit `aha_moment_reached`, and badge Pro features.
5. **Execute Slice 4**: Modernize `pipeline.html` with toasts, inline modal, and mobile snap-scrolling.
6. **Execute Slice 5**: Wire feedback loop rate elevation and audited deal flow metrics.
7. **Run Final gStack Release Audit**: Full test suite pass + headless smoke test before merging to `release/multi-tenancy-platform`.
