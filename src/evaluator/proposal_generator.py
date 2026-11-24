"""Executive Strike Proposal & Pitch Pack Generator for Alaa Eddine Roucadi."""

from typing import Any
from src.evaluator.candidate_profile import CANDIDATE_PROFILE


class StrikeProposalGenerator:
    """Generates customized executive pitches, proposals, and discovery battlecards."""

    @classmethod
    def generate_pitch_pack(cls, lead: dict[str, Any]) -> dict[str, Any]:
        """Generate a complete 4-part executive strike pack with 3 strategic persona lenses."""
        title = lead.get("title", "Technical Delivery Lead")
        company = lead.get("company", "the client")
        daily_rate = lead.get("daily_rate_eur") or 850.0
        if daily_rate < 700:
            recommended_rate = 750.0
        elif daily_rate <= 950:
            recommended_rate = daily_rate
        else:
            recommended_rate = daily_rate

        monthly_billing = recommended_rate * 20
        six_month_value = recommended_rate * 110
        persona = lead.get("target_persona") or "AI Delivery Lead & SDLC Architect"
        strengths = lead.get("matched_strengths") or ["AI-Augmented SDLC", "Scaled Delivery", "Clean Architecture"]
        primary_strength = strengths[0] if strengths else "AI-Augmented SDLC & MCP"
        secondary_strength = strengths[1] if len(strengths) > 1 else "Enterprise Agile Scaling"

        # 1. Lens A: GenAI SDLC & MCP Pioneer (Developer Productivity & AI Toolchain)
        inmail_lens_mcp = (
            f"Hi {company} team — saw your mandate for {title}. "
            f"Over the past 2 years at an enterprise banking tier-1 mandate, I engineered agentic GenAI workflows "
            f"in Jira and MCP developer bridges that cut refinement cycle times by 40% and accelerated code scaffolding by 30%. "
            f"Given your focus on {primary_strength.lower()}, I'd love to share the blueprint and explore if an advisory B2B delivery mandate makes sense."
        )

        proposal_lens_mcp = f"""Subject: B2B Delivery Leadership Mandate · {title} ({company})

Dear Hiring & Engineering Leadership at {company},

I am writing regarding your mandate for {title}. With over a decade of engineering craftsmanship (Clean Architecture, REST APIs, TDD/BDD, AWS) paired with pioneering work in the AI-Augmented SDLC, I specialize in establishing governed, high-velocity developer productivity systems for mission-critical enterprise engineering.

Key Track Record Aligned with {company}:
1. AI-Augmented SDLC & MCP Tooling: Architected agentic Jira/Confluence synthesis and Model Context Protocol (MCP) integrations connecting enterprise backlog context directly to developer coding agents (Cursor, Claude Code), cutting refinement cycle time by 40% and accelerating code scaffolding by 30%.
2. Developer Enablement & Prompt Governance: Spearheaded AI enablement and prompt engineering workshops for 6 product squads (40+ engineers & Product Owners), achieving 85% active adoption of AI-assisted delivery practices.
3. Automated BDD & Quality Gates: Implemented automated BDD test-suite synthesis reducing defects escaping to QA by 35% under strict architectural governance.

Mandate Modality:
• Engagement: 100% Remote B2B / Freelance Contractor
• Daily Rate: €{recommended_rate:.0f}/day (excl. VAT)
• Focus: Developer productivity, MCP toolchain governance, and production-grade AI delivery cadence.

I would welcome a 20-minute exploratory conversation this week to review your current developer workflow bottlenecks.

Warm regards,

Alaa Eddine Roucadi
Technical Delivery Lead & Agile Coach | AI-Augmented SDLC & Scaled Delivery
alaaeddineroucadi@gmail.com | linkedin.com/in/alaaeddineroucadi | +33 6 32 76 87 64"""

        # 2. Lens B: Alignify & Flow Telemetry (Cross-Tribe Dependency & Risk Orchestration)
        inmail_lens_alignify = (
            f"Hi {company} team — noticed your search for {title}. "
            f"As the creator of 'Alignify' (a proprietary Jira portfolio telemetry app in tier-1 banking), "
            f"I help distributed squads eliminate multi-tribe dependency blocking and turn chaotic roadmap commitments into predictable, measured flow. "
            f"Given {company}'s scale, I'd love to share our flow telemetry framework."
        )

        proposal_lens_alignify = f"""Subject: Enterprise Delivery Predictability & Flow Mandate · {title} ({company})

Dear Engineering & Delivery Leadership at {company},

I am writing regarding your mandate for {title}. As cross-functional teams scale, unmanaged cross-tribe dependencies and hidden architectural risks often become the single largest drag on release velocity.

Key Track Record Aligned with {company}:
1. Creator of 'Alignify' Portfolio Telemetry: Designed and deployed a live Jira portfolio application mapping real-time cross-tribe dependencies, risk telemetry, and flow predictability across multiple banking tribes, eliminating late-iteration release blocking.
2. Flow Metrics & Value Stream Optimization: Established Cycle Time, Throughput, and Work-in-Progress (WIP) telemetry dashboards that increased sprint predictability by 45% and resolved systemic delivery friction.
3. Leadership & Executive Alignment: Coached Product Directors, tribe leads, and Scrum Masters across 50+ engineers to synchronize roadmap horizons with actual engineering capacity.

Mandate Modality:
• Engagement: 100% Remote B2B / Freelance Contractor
• Daily Rate: €{recommended_rate:.0f}/day (excl. VAT)
• Focus: Dependency de-risking, flow telemetry, bottleneck eradication, and predictable delivery cadence.

Let us schedule a brief 20-minute discovery call to evaluate your current dependency mapping and delivery predictability.

Warm regards,

Alaa Eddine Roucadi
Technical Delivery Lead & Agile Coach | AI-Augmented SDLC & Scaled Delivery
alaaeddineroucadi@gmail.com | linkedin.com/in/alaaeddineroucadi | +33 6 32 76 87 64"""

        # 3. Lens C: Enterprise Banking & Scaled Agile (SAFe / LeSS Multi-Squad Scaling)
        inmail_lens_safe = (
            f"Hi {company} team — reaching out regarding {title}. "
            f"Having scaled agile delivery across tier-1 banking (Wemanity) and large digital platforms (Axel Springer, SwissCaution), "
            f"I specialize in leading 50+ engineer squads through SAFe/LeSS PI Planning with zero-downtime architectural rigor. "
            f"Happy to connect and share how we stabilized enterprise release cadences."
        )

        proposal_lens_safe = f"""Subject: Scaled Agile Operating Model & Delivery Leadership · {title} ({company})

Dear Leadership at {company},

I am writing regarding your mandate for {title}. With extensive experience scaling complex agile delivery models across regulated tier-1 banking, digital media, and insuretech, I bridge executive strategy with hands-on multi-squad execution.

Key Track Record Aligned with {company}:
1. Large-Scale Agile Scaling (SAFe / LeSS): Orchestrated joint Program Increment (PI) Planning, Scrum of Scrums, and systemic impediment removal across 50+ engineers and 6 squads with 85%+ sprint goal achievement.
2. Zero-Downtime Enterprise Transformations: Guided cloud and microservices transformations (Clean Architecture, REST APIs, CI/CD, AWS) ensuring regulatory compliance and zero operational disruption.
3. Communities of Practice & Agile Maturity: Built delivery guilds, coached Product Owners in 3 Amigos refinement, and established resilient governance frameworks.

Mandate Modality:
• Engagement: 100% Remote B2B / Freelance Contractor
• Daily Rate: €{recommended_rate:.0f}/day (excl. VAT)
• Focus: Operating model stabilization, multi-squad PI cadence, and high-trust delivery governance.

I would be delighted to exchange views during a 20-minute introductory call.

Warm regards,

Alaa Eddine Roucadi
Technical Delivery Lead & Agile Coach | AI-Augmented SDLC & Scaled Delivery
alaaeddineroucadi@gmail.com | linkedin.com/in/alaaeddineroucadi | +33 6 32 76 87 64"""

        # Default fallback hooks (matches Lens A)
        inmail_hook = inmail_lens_mcp
        b2b_proposal = proposal_lens_mcp

        # 3. Discovery Call "3 Amigos" Attack Questions (Positional Authority)
        killer_questions = [
            f"What is currently the single largest bottleneck between your product discovery workshops and your engineering squads committing to production releases?",
            f"How are your developers currently interfacing with AI coding tools (e.g. Cursor, Claude, Copilot) — is it ad-hoc individual usage, or do you have governed MCP / prompt pipelines connected to Jira/Confluence?",
            f"Across your multi-squad architecture, how do you track systemic cross-team dependencies before they blow up sprint goals at the end of the iteration?"
        ]

        # 4. Rate Battlecard & Commercial Justification
        roi_argument = (
            f"At €{recommended_rate:.0f}/day, preventing a single blocked cross-squad dependency or cutting 30% of sprint waste "
            f"across a team of 5-8 engineers saves €15,000 to €25,000 every single sprint in wasted developer capacity. "
            f"The mandate generates an immediate 3x to 5x net ROI in accelerated time-to-market."
        )

        return {
            "inmail_hook": inmail_hook,
            "b2b_proposal": b2b_proposal,
            "killer_questions": killer_questions,
            "active_lens": "mcp_sdlc",
            "lenses": {
                "mcp_sdlc": {
                    "id": "mcp_sdlc",
                    "label": "GenAI SDLC & MCP Tooling",
                    "badge": "AI-Augmented SDLC",
                    "summary": "Focus: Coding agents, MCP servers, BDD automation, -40% refinement cycle time.",
                    "inmail_hook": inmail_lens_mcp,
                    "b2b_proposal": proposal_lens_mcp,
                },
                "alignify_flow": {
                    "id": "alignify_flow",
                    "label": "Alignify & Flow Telemetry",
                    "badge": "Portfolio Telemetry",
                    "summary": "Focus: Cross-tribe dependency mapping, risk telemetry, and flow predictability.",
                    "inmail_hook": inmail_lens_alignify,
                    "b2b_proposal": proposal_lens_alignify,
                },
                "safe_banking": {
                    "id": "safe_banking",
                    "label": "Enterprise Banking & SAFe/LeSS",
                    "badge": "Scaled Delivery",
                    "summary": "Focus: 50+ engineers, regulated banking governance, PI planning, zero downtime.",
                    "inmail_hook": inmail_lens_safe,
                    "b2b_proposal": proposal_lens_safe,
                },
            },
            "rate_battlecard": {
                "recommended_rate_eur": recommended_rate,
                "monthly_billing_eur": monthly_billing,
                "six_month_value_eur": six_month_value,
                "roi_argument": roi_argument,
                "billing_terms": "B2B Contract / 30-day net / Bi-weekly delivery milestones / 100% Remote",
            },
        }
