"""Telegram Alert Dispatcher."""

import hashlib
import logging
from datetime import datetime
import httpx

from src.config import settings
from src.models.lead import ContractLead
from src.models.evaluation import MatchEvaluation, TelegramAlert

logger = logging.getLogger(__name__)


class TelegramDispatcher:
    """Dispatches formatted opportunity alerts to a private Telegram channel/bot."""

    def __init__(self, bot_token: str | None = None, chat_id: str | None = None):
        self.bot_token = bot_token or settings.telegram_bot_token
        self.chat_id = chat_id or settings.telegram_chat_id
        self.api_url = f"https://api.telegram.org/bot{self.bot_token}/sendMessage"

    def format_alert_message(self, lead: ContractLead, evaluation: MatchEvaluation) -> str:
        """Construct high-signal markdown alert."""
        rate_str = lead.compensation.raw_str or "Not Disclosed"
        if lead.compensation.daily_rate_eur:
            rate_badge = f"€{lead.compensation.daily_rate_eur:.0f}/day"
            if lead.compensation.is_high_yield:
                rate_badge += " 💎 HIGH-YIELD"
        else:
            rate_badge = "Rate Negotiable"

        strengths_formatted = "\n".join(f"• {s}" for s in evaluation.matched_strengths[:4]) or "• AI Delivery & Agile Flow"

        region_tag = {
            "europe_uk": "🇪🇺 Europe / UK",
            "gcc_mena": "🇦🇪 GCC / MENA",
            "global": "🌐 Global Remote",
        }.get(lead.region, "🌍 Remote")

        message = (
            f"🚨 <b>NEW TIER-A AI CONTRACT DETECTED</b> (Score: <b>{evaluation.fit_score}/100</b>)\n"
            f"━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━\n"
            f"🏢 <b>Company:</b> {lead.company}\n"
            f"💼 <b>Role:</b> {lead.title}\n"
            f"💰 <b>Rate:</b> {rate_badge} (Stated: {rate_str})\n"
            f"🌍 <b>Location:</b> 100% Remote ({region_tag} - {lead.remote_scope.upper()})\n"
            f"🎯 <b>Persona:</b> {evaluation.target_persona}\n\n"
            f"✨ <b>Matched Strengths:</b>\n"
            f"{strengths_formatted}\n\n"
            f"⚡ <b>Suggested Executive Outreach Hook:</b>\n"
            f"<i>\"{evaluation.outreach_hook}\"</i>\n\n"
            f"🔗 <a href=\"{lead.url}\">View Opportunity & Apply</a>"
        )
        return message

    def dispatch(self, lead: ContractLead, evaluation: MatchEvaluation, dry_run: bool = False) -> TelegramAlert:
        """Send telegram alert or record mock dispatch."""
        message_text = self.format_alert_message(lead, evaluation)
        alert_id = f"alt_{hashlib.sha256(f'{lead.posting_id}_{datetime.now().isoformat()}'.encode()).hexdigest()[:16]}"

        if dry_run or not self.bot_token or not self.chat_id:
            logger.info(f"[DRY-RUN / NO CREDS] Simulated Telegram dispatch for '{lead.title}' at {lead.company}")
            return TelegramAlert(
                alert_id=alert_id,
                posting_id=lead.posting_id,
                channel="telegram",
                status="sent" if dry_run else "skipped",
                message_payload=message_text,
            )

        try:
            with httpx.Client(timeout=10.0) as client:
                resp = client.post(
                    self.api_url,
                    json={
                        "chat_id": self.chat_id,
                        "text": message_text,
                        "parse_mode": "HTML",
                        "disable_web_page_preview": False,
                    },
                )
                resp.raise_for_status()
                logger.info(f"Telegram alert successfully dispatched for {lead.posting_id}")
                return TelegramAlert(
                    alert_id=alert_id,
                    posting_id=lead.posting_id,
                    channel="telegram",
                    status="sent",
                    message_payload=message_text,
                )
        except Exception as e:
            err_msg = str(e)
            if self.bot_token and self.bot_token in err_msg:
                err_msg = err_msg.replace(self.bot_token, "[REDACTED_BOT_TOKEN]")
            logger.error(f"Failed to send Telegram alert: {err_msg}")
            return TelegramAlert(
                alert_id=alert_id,
                posting_id=lead.posting_id,
                channel="telegram",
                status="failed",
                message_payload=message_text,
            )
