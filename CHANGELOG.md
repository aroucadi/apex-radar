# Changelog

All notable changes to **Apex Radar** will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

---

## [1.0.0] - 2026-12-01

### Added
- **Flagship Apex Radar Agent Skill**: Added `.agents/skills/apex-radar` conforming to the Open Agent Skills Standard (`agentskills.io`), certified **Grade A (100.0/100)** by NVIDIA SkillEvaluator with 12/12 Tier 1 checks passed.
- **Universal ATS Ingestion**: Native zero-scraping integration for Greenhouse (`boards-api.greenhouse.io`), Lever (`api.lever.co`), and Ashby (`api.ashbyhq.com`) job boards.
- **Instant URL Strike Probe**: Real-time parsing triggered by keyboard shortcut `<kbd>P</kbd>` in the Web Cockpit or `apex probe --url <url>` via CLI.
- **DOM-Free Content Reduction**: Intelligent HTML cleaner that condenses web postings by 85% before extraction, avoiding fragile CSS selector breakage.
- **Learned Rates & Currency Normalizer**: Multi-currency engine parsing EUR, CHF, GBP, USD, and AED into standardized daily rates with automatic contractor tax indicators (Outside IR35, Swiss commercial invoice).
- **Interactive Web Cockpit**: Modern, responsive dark-mode dashboard built with FastAPI, vanilla responsive CSS, and real-time candidate profile alignment.
- **4-Part Executive Strike Proposals**: Automated synthesis of high-converting InMail Hooks, Executive B2B Framing, Commercial Engagement Terms, and Senior Attack Questions.
- **1-Click Quickstart Installers**: Added cross-platform one-line installers for Linux/macOS (`install.sh`), Windows PowerShell (`install.ps1`), and Python CLI (`quickstart.py`).
- **Comprehensive Test Suite**: 134 automated unit, integration, and API tests with 100% pass rate.
