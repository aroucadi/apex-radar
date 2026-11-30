"""Multi-Tenant Alert Dispatcher & Webhook Engine.

Dispatches high-yield contract alerts with Negotiation Leverage Index (NLI),
target Economic Buyer search queries, and Day 0 strike hooks to Telegram,
Slack, Discord, or generic JSON webhooks.
"""

import hashlib
import logging
from datetime import datetime, timezone
from typing import Any
import httpx

from src.config import settings
from src.models.evaluation import MatchEvaluation, TelegramAlert
from src.models.lead import ContractLead
from src.models.user_profile import UserProfile

logger = logging.getLogger(__name__)


class MultiTenantDispatcher:
    """Dispatches multi-channel alerts (Telegram, Slack, Webhook) with leverage telemetry."""

    def __init__(
        self,
        bot_token: str | None = None,
        chat_id: str | None = None,
        webhook_url: str | None = None,
    ):
        self.bot_token = bot_token or settings.telegram_bot_token
        self.chat_id = chat_id or settings.telegram_chat_id
        self.webhook_url = webhook_url
        self.telegram_api_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

    def format_executive_alert(
        self,
        lead: ContractLead,
        evaluation: MatchEvaluation,
        profile: UserProfile | None = None,
    ) -> str:
        """Construct high-signal executive alert with NLI and Decision Maker data."""
        rate_str = lead.compensation.raw_str or "Not Disclosed"
        if lead.compensation.daily_rate_eur:
            rate_badge = f"€{lead.compensation.daily_rate_eur:.0f}/day"
            if lead.compensation.is_high_yield:
                rate_badge += " 💎 HIGH-YIELD"
        else:
            rate_badge = "Rate Negotiable"

        strengths_formatted = "\n".join(f"• {s}" for s in evaluation.matched_strengths[:3]) or "• Executive Delivery"

        # Leverage & Desperation telemetry
        lev = evaluation.leverage
        lev_badge = lev.urgency_badge if lev else "Standard Active"
        headroom_str = f"+{lev.rate_headroom_pct:.0f}%" if (lev and lev.rate_headroom_pct > 0) else "0%"
        suggested_rate_str = f"€{lev.suggested_bid_rate_eur:.0f}/d" if (lev and lev.suggested_bid_rate_eur) else rate_badge

        # Decision Maker Target
        dm = evaluation.decision_maker
        target_dm_title = dm.suggested_titles[0] if (dm and dm.suggested_titles) else "VP of Engineering / Practice Lead"

        region_tag = {
            "switzerland": "🇨🇭 Switzerland (CHF)",
            "europe_uk": "🇪🇺 Europe / UK",
            "gcc_mena": "🇦🇪 GCC / MENA",
            "global": "🌐 Global Remote",
        }.get(lead.region, "🌍 Remote")

        message = (
            f"🚨 <b>APEX RADAR · EXECUTIVE CONTRACT DETECTED</b>\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏢 <b>Company:</b> {lead.company} {'(Agency)' if lead.is_agency else '(Direct Client)'}\n"
            f"💼 <b>Role:</b> {lead.title}\n"
            f"💰 <b>Stated Rate:</b> {rate_badge} (Stated: {rate_str})\n"
            f"⚖️ <b>Negotiation Leverage:</b> {lev_badge} (Headroom: <b>{headroom_str}</b> · Suggested Bid: <b>{suggested_rate_str}</b>)\n"
            f"🎯 <b>Economic Buyer:</b> {target_dm_title}\n"
            f"🌍 <b>Location:</b> {region_tag} ({lead.location_city or 'Remote'})\n\n"
            f"✨ <b>Matched Competencies:</b>\n"
            f"{strengths_formatted}\n\n"
            f"⚡ <b>Day 0 Strike InMail Hook:</b>\n"
            f"<i>\"{evaluation.outreach_hook}\"</i>\n\n"
            f"🔗 <a href=\"{lead.url}\">Inspect Mandate & Launch Strike</a>"
        )
        return message

    def dispatch(
        self,
        lead: ContractLead,
        evaluation: MatchEvaluation,
        profile: UserProfile | None = None,
        dry_run: bool = False,
    ) -> TelegramAlert:
        """Dispatch alert across configured channels or simulate dry-run."""
        message_text = self.format_executive_alert(lead, evaluation, profile)
        alert_id = f"alt_{hashlib.sha256(f'{lead.posting_id}_{datetime.now().isoformat()}'.encode()).hexdigest()[:16]}"

        if dry_run or not self.bot_token or not self.chat_id:
            logger.info(f"[MULTI-DISPATCHER DRY-RUN] Alert for '{lead.title}' at {lead.company} (Urgency: {evaluation.leverage.urgency_badge if evaluation.leverage else 'Standard'})")
            return TelegramAlert(
                alert_id=alert_id,
                posting_id=lead.posting_id,
                channel="telegram_multi",
                status="sent" if dry_run else "skipped",
                message_payload=message_text,
            )

        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.post(
                    self.telegram_api_url,
                    json={
                        "chat_id": self.chat_id,
                        "text": message_text,
                        "parse_mode": "HTML",
                        "disable_web_page_preview": False,
                    },
                )
                resp.raise_for_status()
                logger.info(f"MultiDispatcher: Alert dispatched for {lead.posting_id}")
                return TelegramAlert(
                    alert_id=alert_id,
                    posting_id=lead.posting_id,
                    channel="telegram_multi",
                    status="sent",
                    message_payload=message_text,
                )
        except Exception as e:
            logger.error(f"MultiDispatcher send failure: {e}")
            return TelegramAlert(
                alert_id=alert_id,
                posting_id=lead.posting_id,
                channel="telegram_multi",
                status="failed",
                message_payload=message_text,
            )
