# Skill Forge Repository Specification (`.agents/skill-spec.md`)

## 1. Repository Identity & Bottleneck

- **Repository Name:** `apex-radar`
- **GitHub URL:** `https://github.com/aroucadi/apex-radar`
- **License:** `[x] MIT` | `[ ] Apache-2.0`
- **Primary Bottleneck:** Independent consultants, fractional leaders, and senior engineers waste hours sifting through noisy job boards with masked compensation, recruiter spam, and junior postings, then manually draft generic proposals that get ignored. Default coding agents lack deterministic rate verification and direct ATS API endpoints.
- **Before vs. After Proof:**
  - *Before:* Developers waste hours scraping web boards, encountering CAPTCHA blocks, missing unlisted day-rate contracts, and sending generic CVs.
  - *After:* Apex Radar queries direct ATS JSON feeds, deterministically verifies rate corridors ($\ge €700/\text{day}$) via `verify_opportunity.py` (exit code `0` in $< 1\text{s}$), scores multi-factor fit ($0\text{–}100$), and generates a 4-part bespoke executive strike proposal.
- **Known Limitations:**
  - Non-standard currency symbols require pre-normalization.
  - Does not bypass CAPTCHA on unconfigured private boards (must ingest via direct ATS JSON endpoints or clean text).
  - Annual salary day-rate conversion assumes standard 220-day consulting year.

---

## 2. Target Harnesses & Installation Contract

*Rule: Every checked harness MUST work via a single copy-paste install command ($\le 60$ seconds).*

- [x] **Google Antigravity** (`.agents/skills/apex-radar/`)
- [x] **Claude Code** (`.claude/skills/apex-radar/`)
- [x] **Codex** (`.agents/skills/apex-radar/`)
- [x] **Hermes** (`~/.hermes/skills/apex-radar/`)
- [x] **OpenClaw** (`.agents/skills/apex-radar/`)
- [x] **OpenCode** (`.agents/skills/apex-radar/`)
- [x] **Pi** (`.agents/skills/apex-radar/`)

---

## 3. Curated Skill Inventory (Target: 1--5 Skills)

| Skill Name (`kebab-case`) | Trigger Keywords / User Intents | Deterministic Script (`scripts/`) | Expected Output & Exit Codes | Line Budget (`< 500`) |
| :--- | :--- | :--- | :--- | :---: |
| `apex-radar` | `sourcing contracts`, `vetting leads`, `b2b mandates`, `rate gating`, `executive proposals` | `scripts/verify_opportunity.py` | `json` (`0` qualified $\ge €700/\text{day}$, `1` disqualified, `2` error) | 150 lines |

---

## 4. Packaging & Visual Proof Checklist

- [x] **Top-Fold `README.md`:** Plain value prop (Line 1) -> Quickstart (Line 2) -> 1-line install (Line 3) -> Trigger-to-Output matrix
- [x] **Zero-Dependency Verification:** `verify_opportunity.py` runs on Python 3 standard library only
- [x] **Hygiene Files:** `LICENSE` (MIT), `CONTRIBUTING.md`, `SECURITY.md`, `CODE_OF_CONDUCT.md`, `SUPPORT.md`, `CHANGELOG.md`
- [x] **NVIDIA SkillEvaluator:** Certified Grade A (100.0/100) across 12 of 12 Tier 1 checks
- [x] **GitHub Topics Configured:** `agent-skills`, `claude-code`, `gemini-cli`, `cursor-skills`, `ai-agents`, `mcp`, `contracts`, `job-radar`
- [x] **Clean Audit Gate:** `python3 ~/.gemini/config/skills/skill-forge/scripts/audit_skill_repo.py . --format table` exits `0`

---

## 5. Launch Campaign Plan (5--7 Day Window)

- **Target Launch Date (Day 1 — Show HN):** 2026-12-02
- **Primary Subreddits (Days 2--4):** `r/ClaudeAI`, `r/LocalLLaMA`, `r/freelance`, `r/datascience`
- **X / Twitter Demo Clip Duration:** 20 seconds (native MP4 in Post 1, repo link in Reply 1)
- **Target Aggregator PRs (Days 5--7):**
  - [x] `VoltAgent/awesome-agent-skills`
  - [x] `heilcheng/awesome-agent-skills`
  - [x] `ComposioHQ/awesome-claude-skills`
  - [x] `travisvn/awesome-claude-skills`
- **48-Hour Patch Commitment (`v1.0.1`):** Reserved for triaging Day 1-3 feedback and community connector requests
