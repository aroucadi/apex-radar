"""Executive Strike Proposal & Pitch Pack Generator for Alaa Eddine Roucadi."""

from typing import Any
from src.evaluator.candidate_profile import CANDIDATE_PROFILE


class StrikeProposalGenerator:
    """Generates customized executive pitches, proposals, and discovery battlecards."""

    @classmethod
    def generate_pitch_pack(cls, lead: dict[str, Any]) -> dict[str, Any]:
        """Generate a complete 4-part executive strike pack for a qualified mandate."""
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

        # 1. High-Conversion InMail Hook (Under 90 words)
        inmail_hook = (
            f"Hi {company} team — saw your opening for {title}. "
            f"Over the past 2 years at an enterprise banking tier-1 mandate, I engineered agentic GenAI workflows "
            f"in Jira and MCP developer bridges that cut refinement cycle times by 40% and stabilized multi-squad flow. "
            f"Given your focus on {primary_strength.lower()}, I'd love to share the blueprint and explore if a high-impact B2B delivery mandate makes sense."
        )

        # 2. Formal B2B Consulting Proposal Letter
        b2b_proposal = f"""Subject: B2B Delivery Leadership Mandate · {title} ({company})

Dear Hiring & Engineering Leadership at {company},

I am writing regarding your mandate for {title}. With over a decade of engineering craftsmanship (Clean Architecture, REST APIs, TDD/BDD, AWS) paired with large-scale agile leadership (SAFe, LeSS, Spotify Model across 50+ engineers), I specialize in scaling predictable production delivery for complex, AI-augmented engineering ecosystems.

Key Track Record Aligned with {company}:
1. AI-Augmented SDLC & MCP Tooling: Architected agentic Jira/Confluence synthesis and Model Context Protocol (MCP) integrations connecting enterprise backlog context directly to developer coding agents, reducing refinement cycle time by 40% and accelerating scaffolding by 30%.
2. Portfolio & Flow Telemetry (Alignify): Built "Alignify", a proprietary Jira portfolio application for real-time cross-tribe dependency mapping, risk telemetry, and flow predictability in tier-1 banking.
3. Scaled Operating Models: Led multi-squad delivery at Axel Springer (cloud migration with zero business downtime), SwissCaution (LeSS coaching with 85% sprint goal achievement over 30+ sprints), and Wemanity.

Mandate Modality:
• Engagement: 100% Remote B2B / Freelance Contractor
• Daily Rate: €{recommended_rate:.0f}/day (excl. VAT)
• Focus: Rapid alignment, developer enablement, dependency de-risking, and production-grade delivery cadence.

I would welcome a 20-minute exploratory conversation this week to review your current delivery bottlenecks and discuss how we can execute this roadmap with zero drag.

Warm regards,

Alaa Eddine Roucadi
Technical Delivery Lead & Agile Coach | AI-Augmented SDLC & Scaled Delivery
alaaeddineroucadi@gmail.com | linkedin.com/in/alaaeddineroucadi | +33 6 32 76 87 64"""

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
            "rate_battlecard": {
                "recommended_rate_eur": recommended_rate,
                "monthly_billing_eur": monthly_billing,
                "six_month_value_eur": six_month_value,
                "roi_argument": roi_argument,
                "billing_terms": "B2B Contract / 30-day net / Bi-weekly delivery milestones / 100% Remote",
            },
        }
