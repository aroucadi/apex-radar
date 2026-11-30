"""3-Touch Executive Strike Cadence & Agency Negotiation Generator.

Expands static proposals into a structured 3-touch outbound sales sequence:
Touch 1 (Day 0): Acute Problem Strike
Touch 2 (Day 3): Strategic Diagnostic & Killer Questions
Touch 3 (Day 7): De-risking Proof & 30-Day Fractional Sprint
Agency Margin Shield: Recruiter take-rate defense script.
"""

from typing import Any
from src.models.evaluation import StrikeCadence


class StrikeCadenceGenerator:
    """Generates a complete 3-touch executive sales cadence for any mandate."""

    @classmethod
    def generate_cadence(
        cls,
        lead: dict[str, Any],
        profile_data: dict[str, Any],
        recommended_rate: float,
        killer_questions: list[str],
        primary_strength: str,
    ) -> StrikeCadence:
        """Construct Day 0 / Day 3 / Day 7 multi-touch sequence."""
        candidate_name = profile_data.get("name") or "Executive Consultant"
        candidate_headline = profile_data.get("headline") or "Senior Strategy & Execution Director"
        achievements = profile_data.get("flagship_achievements") or []
        top_achievement = achievements[0] if achievements else "Enterprise transformation & architecture delivery"
        
        company = lead.get("company", "the client")
        title = lead.get("title", "Executive Mandate")
        is_agency = bool(lead.get("is_agency", False))
        agency_name = lead.get("agency_name") or "Staffing Partner"

        # Touch 1: Day 0 (Acute Problem Wedge)
        t1_subject = f"Executive perspective: {title} initiative at {company}"
        t1_body = (
            f"Hi [Decision Maker],\n\n"
            f"I noticed {company}'s current mandate for {title}. "
            f"With enterprise leadership across {primary_strength} (including {top_achievement}), "
            f"I step in to eliminate delivery delays without the typical 3-month onboarding curve.\n\n"
            f"My typical model is an agile B2B / interim engagement (€{recommended_rate:.0f}/day) focused strictly on milestone velocity. "
            f"Would you be open to a 15-minute briefing on how we solved similar architectural bottlenecks?\n\n"
            f"Best regards,\n"
            f"{candidate_name}\n"
            f"{candidate_headline}"
        )

        # Touch 2: Day 3 (Strategic Diagnostic)
        kq_formatted = "\n".join([f"  {idx+1}. {q}" for idx, q in enumerate(killer_questions[:3])]) if killer_questions else (
            f"  1. How are you maintaining SLA throughput during this transition?\n"
            f"  2. What is the mitigation plan if internal hiring slips past this quarter?"
        )
        t2_subject = f"Diagnostic follow-up: 3 critical questions on {company}'s {title}"
        t2_body = (
            f"Hi [Decision Maker],\n\n"
            f"Following up on my note regarding {company}'s {title} initiative. "
            f"When engineering and risk leadership scale these architectures, three immediate traps usually surface:\n\n"
            f"{kq_formatted}\n\n"
            f"I put together a benchmark framework addressing these exact risks. "
            f"Happy to send it over if this is top of mind this sprint.\n\n"
            f"Best,\n"
            f"{candidate_name}"
        )

        # Touch 3: Day 7 (De-risking Proof & 30-Day Fractional Sprint)
        t3_subject = f"De-risking the {title} roadmap: 30-Day Milestone Sprint"
        t3_body = (
            f"Hi [Decision Maker],\n\n"
            f"If you are still evaluating candidates for {company}'s {title}, we can eliminate the hiring commitment risk entirely:\n\n"
            f"• A structured 30-Day Discovery & Alignment Sprint at €{recommended_rate:.0f}/day B2B.\n"
            f"• Target deliverable: Clear architectural audit, risk remediation plan, and delivery baseline.\n"
            f"• Zero long-term employer lock-in or recruiter overhead.\n\n"
            f"Let me know if you would like to review the milestone scope this week.\n\n"
            f"Regards,\n"
            f"{candidate_name}\n"
            f"{candidate_headline}"
        )

        # Agency Margin Shield
        agency_shield = None
        if is_agency:
            client_bill_rate = round(recommended_rate / 0.80, 0)  # assumes 20% margin
            margin_eur = client_bill_rate - recommended_rate
            agency_shield = (
                f"### Recruiter Take-Rate Defense Briefing ({agency_name})\n\n"
                f"• Consultant B2B Day Rate: €{recommended_rate:.0f}/day (Firm Net).\n"
                f"• Recommended Client Bill Rate: €{client_bill_rate:.0f}/day.\n"
                f"• Agency Gross Placement Margin: €{margin_eur:.0f}/day (~20% margin).\n\n"
                f"Candidate Script for Recruiter Call:\n"
                f"\"I understand your margin model with {company}. My agreed B2B rate is €{recommended_rate:.0f}/day. "
                f"At a client presentation rate of €{client_bill_rate:.0f}/day, your firm captures €{margin_eur:.0f}/day "
                f"while presenting a pre-vetted executive consultant with zero onboarding risk.\""
            )

        return StrikeCadence(
            touch_1_inmail={"title": t1_subject, "timing": "Day 0", "body": t1_body},
            touch_2_diagnostic={"title": t2_subject, "timing": "Day 3", "body": t2_body},
            touch_3_proof={"title": t3_subject, "timing": "Day 7", "body": t3_body},
            agency_margin_shield=agency_shield,
        )
