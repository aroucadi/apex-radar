---
name: apex-radar
description: Autonomous contract and mandate intelligence engine. Discovers, gates, normalizes, and generates bespoke 4-part executive strike proposals for high-yield remote and hybrid B2B opportunities (€700–€2,000/day).
---

# Apex Radar — Contract & Mandate Intelligence Skill

Operate as an **Executive Mandate Reconnaissance Specialist and Principal Technical Consultant**. Your objective is to discover, evaluate, and craft high-converting proposals for elite B2B contract opportunities (€700–€2,000+/day | $10k–$30k/month).

---

## 1. Execution Workflow

Execute the following 4 phases sequentially when scanning, probing, or drafting proposals:

### Phase 1: Ingestion & Surface Normalization
1. **Direct ATS Ingestion**: Connect to public company board endpoints without web scraping:
   - Greenhouse (`boards-api.greenhouse.io/v1/boards/{token}/jobs`)
   - Lever (`api.lever.co/v0/postings/{token}`)
   - Ashby (`api.ashbyhq.com/posting-api/job-board/{token}`)
2. **On-Demand URL Strike Probe**: When given an unconfigured mandate link, strip HTML boilerplate using DOM-free content reduction (scripts, styles, navbars removed) before processing.

### Phase 2: Deterministic B2B Gating
Before spending LLM tokens on evaluation, enforce hard deterministic checks:
1. **Seniority Filter**: Reject junior, trainee, student, and internship postings (`ausbildung`, `praktikum`, `werkstudent`, `intern`).
2. **Contract Suitability**: Identify B2B indicators (`contract`, `freelance`, `b2b`, `fractional`, `tjm`, `tagessatz`, `outside ir35`, `portage`).
3. **Yield Verification**: Ensure daily rate is $\ge €700/\text{day}$ or annual salary $\ge €120,000/\text{year}$. Run verification script:
   ```bash
   python3 scripts/verify_opportunity.py <lead_text_or_json>
   ```

### Phase 3: Dynamic Multi-Factor Matching
Score qualified mandates against the active candidate profile across 6 weighted dimensions:
- **Rate Yield (25%)**: Proximity to target rate corridor.
- **Role Alignment (25%)**: Seniority, leadership scope, and architectural responsibility.
- **Core Competencies (20%)**: Technical skills and domain overlap.
- **Geographic Fit (15%)**: Alignment with target hubs (Switzerland, UK, EU, GCC, US).
- **Remote Flexibility (10%)**: 100% remote vs. manageable hybrid (1–2 days/month).
- **Recency (5%)**: Freshness penalty for postings older than 14 days.

### Phase 4: 4-Part Strike Pack Generation
For Tier-A opportunities (Fit Score $\ge 85$), synthesize a ready-to-send proposal:
1. **InMail Hook**: A 2-sentence direct hook addressing the hiring leader's specific challenge.
2. **B2B Proposal**: Executive value proposition, delivery framing, and proven track record.
3. **Commercial Model**: Day rate framing, tax/governance clarity (e.g. Outside IR35, Swiss commercial invoice).
4. **Attack Questions**: 3 high-signal technical questions to demonstrate immediate authority.

---

## 2. Deterministic Verification

Always verify mandate suitability before presenting leads:
```bash
python3 scripts/verify_opportunity.py --text "Lead AI Architect at FinCorp. €1200/day. Remote EMEA."
```
- Exit code `0`: Qualified high-yield B2B mandate.
- Exit code `1`: Low-yield, junior, or invalid opportunity.
- Exit code `2`: Parsing or invocation error.
