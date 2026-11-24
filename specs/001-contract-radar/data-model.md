# Data Model & Domain Specification: Remote AI Contract Radar

**Feature Branch**: `001-contract-radar`  
**Specification File**: `specs/001-contract-radar/spec.md`  
**Status**: Approved  

---

## 1. Domain Entities & Pydantic Schemas

```mermaid
erDiagram
    RAW_POSTING ||--o| CONTRACT_LEAD : "gates & deduplicates into"
    CONTRACT_LEAD ||--|| MATCH_EVALUATION : "evaluated as"
    MATCH_EVALUATION ||--o| ALERT_EVENT : "triggers if Tier-A"
    SYNC_RUN ||--o{ RAW_POSTING : "records"

    RAW_POSTING {
        string raw_id PK
        string source_platform
        string external_id
        string title
        string company
        string location_raw
        string full_text
        datetime published_at
        string raw_url
        datetime ingested_at
    }

    CONTRACT_LEAD {
        string posting_id PK "SHA256 Fingerprint"
        string source_platform
        string title
        string company
        string region "europe_uk | gcc_mena | global"
        boolean is_remote
        string remote_scope "worldwide | emea | europe | us_remote"
        boolean is_contract
        string contract_type "freelance | b2b | contract | fractional"
        float daily_rate_eur
        string original_rate_str
        string currency
        boolean is_high_yield "daily_rate_eur >= 700"
        datetime published_date
        integer age_days
        string url
        string status "active | stale | archived"
    }

    MATCH_EVALUATION {
        string evaluation_id PK
        string posting_id FK
        integer fit_score "0 - 100"
        string tier "Tier-A | Tier-B | Tier-C"
        string target_persona
        json matched_strengths
        json concerns_or_gaps
        string outreach_hook
        string evaluator_model "gemini-1.5-flash | rule-fallback"
        datetime evaluated_at
    }

    ALERT_EVENT {
        string alert_id PK
        string posting_id FK
        string channel "telegram"
        string status "sent | failed | skipped"
        text message_payload
        datetime sent_at
    }

    SYNC_RUN {
        string run_id PK
        datetime started_at
        datetime completed_at
        integer raw_fetched
        integer gated_passed
        integer deduplicated
        integer tier_a_count
        integer alerts_sent
        string status "success | partial | error"
    }
```

---

## 2. Pydantic Models (`src/models/`)

### `Compensation`
```python
class Compensation(BaseModel):
    raw_str: str | None = None
    currency: str = "EUR"  # EUR, GBP, USD, AED, SAR
    min_amount: float | None = None
    max_amount: float | None = None
    period: str = "day"  # hour, day, month, year
    daily_rate_eur: float | None = None
    is_high_yield: bool = False  # True if daily_rate_eur >= 700
```

### `ContractLead`
```python
class ContractLead(BaseModel):
    posting_id: str  # SHA256(title|company|clean_desc[:300])
    source_platform: str  # free_work, jobserve, himalayas, jobicy, etc.
    external_id: str
    title: str
    company: str
    company_domain: str | None = None
    region: str  # "europe_uk", "gcc_mena", "global"
    is_remote: bool
    remote_scope: str  # "worldwide", "emea", "europe", "country_restricted"
    is_contract: bool
    contract_type: str  # "freelance", "b2b", "interim", "fractional"
    compensation: Compensation
    published_date: datetime
    age_days: int
    url: str
    full_description: str
    skills_detected: list[str] = []
    created_at: datetime = Field(default_factory=datetime.utcnow)
```

### `MatchEvaluation`
```python
class MatchEvaluation(BaseModel):
    posting_id: str
    fit_score: int = Field(ge=0, le=100)
    tier: Literal["Tier-A", "Tier-B", "Tier-C"]
    target_persona: str  # "AI Delivery Lead", "AI-Augmented SDLC Architect", "Enterprise Agile Scaling", "Fractional Head of Delivery"
    matched_strengths: list[str]
    concerns_or_gaps: list[str]
    outreach_hook: str
    evaluator_model: str
    evaluated_at: datetime = Field(default_factory=datetime.utcnow)
```

### `TelegramAlert`
```python
class TelegramAlert(BaseModel):
    posting_id: str
    title: str
    company: str
    region: str
    daily_rate_eur: float | None
    is_high_yield: bool
    fit_score: int
    tier: str
    target_persona: str
    matched_strengths: list[str]
    outreach_hook: str
    url: str
    formatted_message: str
```

---

## 3. SQLite Database Schema (`data/radar.db`)

```sql
CREATE TABLE IF NOT EXISTS raw_postings (
    raw_id TEXT PRIMARY KEY,
    source_platform TEXT NOT NULL,
    external_id TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT,
    location_raw TEXT,
    full_text TEXT,
    published_at TIMESTAMP,
    raw_url TEXT,
    ingested_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS contract_leads (
    posting_id TEXT PRIMARY KEY,
    source_platform TEXT NOT NULL,
    external_id TEXT NOT NULL,
    title TEXT NOT NULL,
    company TEXT NOT NULL,
    region TEXT NOT NULL,
    is_remote BOOLEAN NOT NULL,
    remote_scope TEXT NOT NULL,
    is_contract BOOLEAN NOT NULL,
    contract_type TEXT NOT NULL,
    daily_rate_eur REAL,
    original_rate_str TEXT,
    currency TEXT,
    is_high_yield BOOLEAN NOT NULL DEFAULT 0,
    published_date TIMESTAMP NOT NULL,
    age_days INTEGER NOT NULL,
    url TEXT NOT NULL,
    full_description TEXT,
    skills_detected TEXT, -- JSON array
    status TEXT NOT NULL DEFAULT 'active',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS match_evaluations (
    evaluation_id TEXT PRIMARY KEY,
    posting_id TEXT NOT NULL,
    fit_score INTEGER NOT NULL,
    tier TEXT NOT NULL,
    target_persona TEXT NOT NULL,
    matched_strengths TEXT NOT NULL, -- JSON array
    concerns_or_gaps TEXT NOT NULL, -- JSON array
    outreach_hook TEXT NOT NULL,
    evaluator_model TEXT NOT NULL,
    evaluated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (posting_id) REFERENCES contract_leads(posting_id)
);

CREATE TABLE IF NOT EXISTS alert_history (
    alert_id TEXT PRIMARY KEY,
    posting_id TEXT NOT NULL,
    channel TEXT NOT NULL,
    status TEXT NOT NULL,
    message_payload TEXT NOT NULL,
    sent_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (posting_id) REFERENCES contract_leads(posting_id)
);

CREATE TABLE IF NOT EXISTS sync_runs (
    run_id TEXT PRIMARY KEY,
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    raw_fetched INTEGER DEFAULT 0,
    gated_passed INTEGER DEFAULT 0,
    deduplicated INTEGER DEFAULT 0,
    tier_a_count INTEGER DEFAULT 0,
    alerts_sent INTEGER DEFAULT 0,
    status TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_leads_region ON contract_leads(region);
CREATE INDEX IF NOT EXISTS idx_leads_rate ON contract_leads(daily_rate_eur DESC);
CREATE INDEX IF NOT EXISTS idx_leads_published ON contract_leads(published_date DESC);
CREATE INDEX IF NOT EXISTS idx_eval_score ON match_evaluations(fit_score DESC);
```

---

## 4. Normalization Rules & Currency Conversion Rates

| Currency | Symbol | Day Rate Multiplier (to EUR) | Hourly Multiplier (to Daily EUR) |
| :--- | :--- | :--- | :--- |
| **EUR** | € | $1.00$ | $8.0$ |
| **GBP** | £ | $1.17$ | $8.0 \times 1.17 = 9.36$ |
| **USD** | \$ | $0.92$ | $8.0 \times 0.92 = 7.36$ |
| **AED** | AED | $0.25$ | $8.0 \times 0.25 = 2.00$ |
| **SAR** | SAR | $0.245$ | $8.0 \times 0.245 = 1.96$ |
| **CHF** | CHF | $1.06$ | $8.0 \times 1.06 = 8.48$ |

*High-Yield Threshold*: If `daily_rate_eur >= 700.0`, `is_high_yield = True`.
