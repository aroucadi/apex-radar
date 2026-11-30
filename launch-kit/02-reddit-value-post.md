# Days 2–4 Launch Draft: Reddit (`r/freelance` / `r/consulting` / `r/LocalLLaMA` / `r/Python`)

## Suggested Title
`I got tired of spending 15 hours a week looking for high-ticket remote contracts (€800–€1,800/day), so I built an open-source ATS ingestion engine with DOM-free extraction and instant proposal generation`

## Post Body

If you do high-ticket freelancing, fractional leadership, or technical contracting, you already know the problem: **job boards are broken**.

Macro platforms (Indeed, LinkedIn Jobs, generic aggregators) are built for volume permanent recruiting. They flood you with:
- Junior/mid roles disguised as "leads"
- Recruiter spam reposting the same role 12 times
- Lowball permanent salaries with no daily rate transparency
- Incessant bot-blocking if you try to automate your search

The highest-yield contracts (€800–€1,800/day in Switzerland/UK/EU/US) are usually posted directly onto company ATS portals (Greenhouse, Lever, Ashby) or niche regional boards, often without being indexed on major aggregators for days.

A few weeks ago, I decided to build a proper engineering solution to automate this entire workflow. It’s called **Apex Radar**, and today I'm open-sourcing the entire codebase.

### What the Engine Does:

1. **Direct Public ATS Ingestion (No Fragile Scraping):**
   Instead of writing brittle BeautifulSoup scripts that break when HTML classes change, it pulls directly from public JSON APIs exposed by enterprise ATS portals:
   - Greenhouse (`boards-api.greenhouse.io/v1/boards/{company}/jobs`)
   - Lever (`api.lever.co/v0/postings/{company}`)
   - Ashby (`api.ashbyhq.com/posting-api/job-board/{company}`)
   - Regional feeds across Switzerland, UK (Outside IR35), Germany, and Global Remote.

2. **DOM-Free HTML Reduction:**
   When ingesting arbitrary external career links, it strips out scripts, CSS, SVGs, and header navbars, shrinking raw HTML by ~85% before sending clean markdown/text to an LLM for structured extraction.

3. **Deterministic B2B Gating & Dynamic Matching:**
   A deterministic gater immediately drops permanent positions, low-yield roles (<€700/day), and equity-only schemes *before* calling any AI APIs. The remaining mandates are scored against your specific profile across 6 weighted dimensions.

4. **Instant URL Strike Probe (<kbd>P</kbd>):**
   You can drop any raw URL or contract text into the terminal or web cockpit (shortcut: <kbd>P</kbd>), and in <2s it extracts compensation, calculates your match score, and generates a 4-part executive proposal (Value Hook, Strategic Levers, Commercial Terms, and Attack Questions to ask the client).

### Tech Stack & Architecture:
- Python 3.11+ / FastAPI / SQLite (WAL mode) / Pydantic v2
- Tested with 134 automated unit/integration tests (`py -m pytest`)
- Zero dead code (`ruff check` clean)
- Permissive MIT License
- 60-second local install via Docker or `pip install -r requirements.txt`

### Honest Lessons & Edge Cases:
- Many enterprise listings don't explicitly list compensation. We built a `LearnedRatesRegistry` that learns typical market rates for specific tech titles and regional hubs to estimate yields when explicit figures are omitted.
- Full text DOM-free extraction works great on 95% of company job portals, but SPAs with zero server-side rendering still benefit from pasting the raw text directly into the probe modal.

The repo is completely open source:
👉 **GitHub**: https://github.com/<owner>/remote-ai-contract-radar

I'd love to hear your thoughts on contract rate normalization or features that would make your mandate search faster.
