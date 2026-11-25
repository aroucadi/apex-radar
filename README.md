# Apex Radar // Remote AI Contract Radar ⚡

> **Autonomous High-Ticket Contract & Remote Advisory Intelligence Cockpit**  
> Tailored specifically for **Alaa Eddine Roucadi** (Technical Delivery Lead & Senior Agile Coach | AI-Augmented SDLC & Scaled Delivery).

[![Production Live](https://img.shields.io/badge/Production%20Live-Cloud%20Run-green.svg)](https://apex-radar-app-592834219346.us-central1.run.app)
[![Persistence](https://img.shields.io/badge/Persistence-Google%20Cloud%20Firestore-blue.svg)](https://console.cloud.google.com/firestore/databases/apex-radar-db?project=vyra-509011)
[![Automated Sync](https://img.shields.io/badge/Automated%20Sync-Cloud%20Scheduler%20(4h)-orange.svg)](https://console.cloud.google.com/cloudscheduler?project=vyra-509011)

---

## 🌐 Live Production Deployment

- **Live Web Cockpit**: [https://apex-radar-app-592834219346.us-central1.run.app](https://apex-radar-app-592834219346.us-central1.run.app)
- **GCP Project**: `vyra-509011`
- **Region**: `us-central1`

---

## 🎯 Strategic Priority Markets & Connectors

Unlike macro job scrapers that monitor generic permanent employment, Apex Radar is tuned exclusively for **high-ticket remote contracts & fractional leadership mandates (€700–€1,500+/day | $10k–$22k/month)**:

1. **🇨🇭 Switzerland & DACH (Priority Rank 1 / P0 — Top Weight)**
   - **Target Rates**: CHF 1,000 – CHF 1,800/day (€1,060 – €1,900/day).
   - **Key Hubs**: Zurich, Geneva, Lausanne, Basel, Bern, Zug, Nyon, Swiss Remote.
   - **Anchor Experience**: Direct mandate track record with **SwissCaution (Nyon, Switzerland)** leading LeSS & digital platform delivery squads.
   - **Feeds & Connectors**: `SwissDevJobs` API, `Jobicy Switzerland` Remote API, `Free-Work Switzerland` RSS.
   - **Scoring**: Dedicated **+15 bonus points** and auto-customized Swiss governance outreach hooks.

2. **🇬🇧 United Kingdom & Pan-Europe (Priority Rank 1)**
   - **Target Rates**: £600 – £1,000+/day (€700 – €1,200/day), focused on **Outside IR35** remote contracts.
   - **Key Hubs**: London Tech Hubs, UK Remote, France, Germany, Benelux, Nordics.
   - **Anchor Experience**: Enterprise Banking & FinTech digital transformation mandates.
   - **Feeds & Connectors**: `Jobicy UK` API, `Jobicy Europe` API, `Free-Work IT Freelance` RSS, `We Work Remotely` Management & DevOps.
   - **Scoring**: Dedicated **+10 bonus points** for Outside IR35 and £/day compensation.

3. **🇦🇪/🇸🇦 GCC & Middle East (Priority Rank 2)**
   - **Target Rates**: AED 3,500 – AED 6,000/day ($950 – $1,600/day), tax-free advisory.
   - **Key Hubs**: UAE (Dubai, Abu Dhabi), Saudi Arabia (Riyadh, NEOM, PIF programs), Qatar (Doha).
   - **Anchor Experience**: AI operating model enablement, multi-squad agile scaling, and cloud modernization.
   - **Feeds & Connectors**: `Jobicy UAE` API, `We Work Remotely` Product & DevOps EMEA.
   - **Scoring**: Dedicated **+10 bonus points** and GCC digital transformation pitch hooks.

4. **🌐 Global 100% Remote (Priority Rank 3)**
   - **Target Rates**: $800 – $1,400/day, worldwide tech scaleups.
   - **Feeds & Connectors**: `RemoteOK` API (with explicit rate tags), `Jobicy Anywhere`, `Remotive`, `We Work Remotely` Programming.

---

## 🏛️ Isolated Google Cloud Infrastructure (`vyra-509011`)

Every cloud resource is strictly isolated and prefixed with `apex-radar-*`:

| Resource Type | Resource Name | Role & Configuration |
| :--- | :--- | :--- |
| **Service Account** | `apex-radar-sa@vyra-509011.iam.gserviceaccount.com` | Least-privilege IAM service account (`roles/datastore.user`) |
| **Artifact Registry** | `us-central1-docker.pkg.dev/vyra-509011/apex-radar-repo` | Dedicated Docker container image repository |
| **Cloud Run** | `apex-radar-app` | Scale-to-zero serverless backend + frontend (512MB RAM, 1 vCPU, 0 min instances for €0 idle cost) |
| **Firestore Database** | `apex-radar-db` | Dedicated native Firestore database in `us-central1` (zero collision with default database) |
| **Cloud Scheduler** | `apex-radar-sync-job` | Recurring cron trigger (`0 */4 * * *`, Europe/Paris) triggering automated background radar scans |

---

## ⚡ CLI & Local Development

```bash
# Ingest and scan across all regional feeds
py -m src.cli scan --dry-run

# Display portfolio telemetry
py -m src.cli stats

# Filter and list top Tier-A opportunities
py -m src.cli list --high-yield

# Launch local dashboard server
py -m src.cli serve --port 8080
```

---

## 🧪 Automated Test Suite

Full test coverage across connectors, deduplication, normalizers, evaluators, and UI:
```bash
py -m pytest
# 41 passed in 1.83s
```
