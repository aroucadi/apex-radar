# Days 2–3 Launch Draft: X / Twitter Video Thread

## Tweet 1 (Hook + Native Terminal Video)
Finding high-yield remote contracts (€800–€1,800/day) usually means spending 15 hours a week digging through 20 different ATS job portals.

I got tired of it, so I built Apex Radar: an open-source autonomous engine that ingests directly from Greenhouse/Lever/Ashby APIs, filters low-pay noise, and generates tailor-made executive proposals in 2 seconds.

Here's how it works:
[Attach: 20-second assets/demo.gif or demo.mp4]

---

## Tweet 2 (Under the Hood / Engineering)
Why not just scrape job boards?

1. Web scrapers get blocked by Cloudflare.
2. Macro job boards are 90% permanent recruiter reposts.

Apex Radar pulls directly from enterprise public JSON board APIs (Greenhouse, Lever, Ashby) + regional feeds across Switzerland, UK (Outside IR35), DACH, and Global Remote. Zero scraping fragility.

---

## Tweet 3 (Instant URL Strike Probe)
My favorite feature: the Instant Strike Probe (<kbd>P</kbd>).

See a mandate on Twitter or LinkedIn?
Drop the link into the CLI or Cockpit. In <2s, it:
1. Strips DOM bloat by 85%
2. Extracts daily rates & currency
3. Scores fit against your resume
4. Generates a 4-part bespoke executive pitch pack

---

## Tweet 4 (Architecture & Open Source)
Built with Python 3.11, FastAPI, Pydantic v2, and SQLite (WAL mode).
- 134 hermetic automated tests passing
- 0 ruff lint errors / zero dead code
- MIT Licensed
- 60-second install: `git clone ... && py -m src.cli serve`

Code & Docs: https://github.com/<owner>/remote-ai-contract-radar
