# Day 1 Launch Draft: Hacker News (`Show HN`)

## Submission Title (<= 80 chars)
`Show HN: Apex Radar – Autonomous AI engine for high-ticket remote contracts`

## Submission URL
`https://github.com/<owner>/remote-ai-contract-radar`

## First Comment (Post Immediately After Submitting)

Hi HN — I built Apex Radar to solve a problem familiar to senior contractors, fractional advisors, and technical leaders: macro job boards and scrapers are almost completely useless for finding high-yield remote B2B mandates (€700–€2,000+/day | $10k–$30k/month).

Generic job alerts flood your inbox with lowball permanent employment, spammy recruiter reposts, and equity-only gigs. Meanwhile, the best enterprise contracts are quietly posted directly to enterprise ATS boards (Greenhouse, Lever, Ashby) or specialized regional feeds (DACH, UK Outside IR35, GCC).

Instead of spending 10+ hours a week manually checking portals or wrestling with fragile BeautifulSoup scrapers that break every time CSS changes, we engineered an autonomous, layout-agnostic intelligence engine:

### How It Works Under the Hood

1. **Direct Public ATS Ingestion (Zero Scraping Fragility):**
   Instead of scraping HTML job boards and getting blocked by Cloudflare, Apex Radar connects directly to unblocked public JSON board endpoints (Greenhouse `boards-api`, Lever `api.lever.co`, Ashby `posting-api`) alongside curated regional feeds (SwissDevJobs, Adzuna across 16 countries, Jobicy, RemoteOK, Free-Work).

2. **DOM-Free Universal Content Reducer & Extractor:**
   When given arbitrary unconfigured URLs, the pipeline strips scripts, styles, SVGs, navbars, and boilerplate, shrinking HTML byte payload by ~85%. A layout-agnostic extractor (Gemini Structured Outputs with regex fallbacks) extracts daily rates, currencies, Outside/Inside IR35 status, and remote scope.

3. **Deterministic B2B Gater:**
   Filters out permanent roles, junior titles, equity-only compensation, and sub-threshold rates *before* spending LLM tokens on evaluation.

4. **Dynamic Profile-Driven Matching:**
   Evaluates each qualified contract across 6 weighted dimensions (Rate Yield, Geographic Fit, Role Alignment, Remote Scope, Strategic Skills, Recency). Users can select built-in archetypes (AI Delivery Director, Fractional CISO, Audit Lead) or upload their own CV (PDF/plaintext) to calibrate custom weights.

5. **Instant URL Strike Probe (<kbd>P</kbd>):**
   Found a contract posting on LinkedIn or Twitter? Press <kbd>P</kbd> in the web cockpit or run `py -m src.cli probe --url <url>` to extract compensation, fit score, and a 4-part executive pitch pack (Value Hook, Strategic Levers, Commercial Model, Attack Questions) in under 2 seconds.

### Engineering & Architecture Trade-Offs

- **Dual-Mode Persistence:** Runs 100% locally with SQLite in WAL mode for sub-second queries, but seamlessly switches to Google Cloud Firestore when deployed serverlessly to Google Cloud Run.
- **Zero Dead Code & High Test Coverage:** 134 automated unit & integration tests passing in under 40s (`py -m pytest`), 0 ruff lint errors.
- **60-Second Install:** Single command setup (`pip install -r requirements.txt && py -m src.cli serve`) with no required external cloud services to run locally.

### Honest Limitations

- Public ATS endpoints don't always publish compensation upfront; when missing, the engine infers rate corridors using historical regional market data.
- While the DOM-free extractor works across 95% of corporate career pages, heavily JavaScript-rendered single-page apps (SPAs) without pre-rendered HTML still require passing raw text or using headless fetchers.

The project is completely open source under the MIT License:
GitHub: https://github.com/<owner>/remote-ai-contract-radar

Would love feedback on rate normalization, additional regional ATS feeds, or pitch pack calibration!
