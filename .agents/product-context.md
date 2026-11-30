---
version: "1.0"
product_name: "Apex Radar"
product_category: "Executive AI & Tech Contract Intelligence Terminal"
target_ttv_minutes: 0.5
conversion_baseline_pct: 5.0
target_conversion_pct: 50.0
aha_moment_event: "aha_moment_reached"
---

# Apex Radar: Product Onboarding & Activation Context

This document establishes the behavioral, psych-energy, and product activation foundations for Apex Radar. It serves as the canonical source of truth for first-run experiences and telemetry validation under the `onboarding-excellence` framework.

---

## 1. Ideal Customer Profile (ICP)
- **Primary Persona**: Senior Tech & AI Executive / Fractional Director / Independent Advisory Consultant (€700–€2,000+/day, Outside IR35, B2B, PJ, Interim).
- **Target Disciplines**: AI Delivery & GenAI Engineering, Data Architecture & Lakehouses, Cybersecurity/CISO, SOX/ITGC Internal Audit, Cloud & Platform Infrastructure.
- **Emotional State upon Landing**: Seeking high-leverage contract opportunities; skeptical of generic job scrapers; low patience for visual clutter, endless surveys, or complex setup tours.
- **Immediate Goal**: "Show me high-paying contracts that actually fit what I do, and give me the exact words to pitch the hiring manager directly."

---

## 2. Jobs-to-be-Done (JTBD)
- **Core Functional Job**:
  > **When** I land on Apex Radar to find senior consulting and contract mandates,  
  > **I want to** immediately see high-yield opportunities calibrated to my specific technical DNA with ready-to-send executive strike proposals,  
  > **So I can** initiate direct outreach to decision-makers in under 60 seconds without wasting hours browsing noisy job boards.
- **Secondary Job 1 (Zero-Friction Evaluation)**:
  > **When** I visit the app for the first time without my CV handy,  
  > **I want to** click a single pre-configured executive archetype (e.g. AI Delivery Director or Fractional CISO),  
  > **So I can** instantly test the radar's matching accuracy and strike proposals with zero setup effort.
- **Secondary Job 2 (Fast Personalization)**:
  > **When** I decide to calibrate the radar to my real experience,  
  > **I want to** drop my CV or paste my LinkedIn summary in one field,  
  > **So I can** see my personal radar feed update dynamically in real time.

---

## 3. The Aha Moment & Value Delivery Threshold
- **Aha Moment Definition**: The user reviews their first top-matched contract lead ($\ge 80\%$ fit) and sees the ready-to-send Executive Strike Proposal + Negotiation Leverage Index (NLI) tailored to that specific mandate.
- **Telemetry Event**: `aha_moment_reached`
- **Required Event Properties**:
  - `posting_id`: Identifier of the inspected mandate.
  - `fit_score`: Semantic match score ($\ge 50$).
  - `daily_rate_eur`: Estimated daily billable rate (€).
  - `action_type`: `"pitch_viewed"`, `"pitch_copied"`, or `"cadence_inspected"`.
  - `elapsed_ms`: Time taken from arrival to Aha Moment ($< 60,000$ ms target).
- **Target Time-to-Value (TTV)**: $\le 30$ seconds.

---

## 4. Onboarding Funnel Architecture (Reforge Growth Loop)

```
[Arrival] 
   │
   ▼
[Step 1: Welcome & Focus Gateway]
   ├── Path A: 1-Click Executive Archetype Sandbox (Instant Gratification: < 10s)
   └── Path B: 1-Click Drop CV / Paste LinkedIn Bio (Personalized: < 30s)
   │
   ▼
[Step 2: Instant Matched Mandates]
   ├── Curated Top 3 High-Yield Opportunities
   └── Clear "Why this matches you" Signal Badges
   │
   ▼
[Step 3: Aha Moment Reached]
   ├── Inspect Mandate & One-Click Copy Day 0 Strike InMail
   └── Fire `aha_moment_reached`
   │
   ▼
[Habit Loop: Enter Full Radar Cockpit]
   └── Progressive disclosure into Deal Pipeline, Simulator, and Multi-Region Feeds
```

---

## 5. Standard Telemetry Events
1. `onboarding_started`: Triggered immediately when first-time visitor lands on `/`.
2. `onboarding_step_completed`: Fired upon selecting an archetype or submitting CV text.
3. `setup_completed`: Fired when profile DNA calibration is applied and leads are rendered.
4. `aha_moment_reached`: Fired when candidate views/copies their first matched strike pitch.
5. `onboarding_abandoned`: Fired if user skips or dismisses before interacting with a match.
