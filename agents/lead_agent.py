import logging

from telegram import Update
from telegram.ext import (
    CommandHandler,
    ContextTypes,
    ConversationHandler,
    MessageHandler,
    filters,
)

from config import GROK_API_KEY
from database import create_lead, get_latest_leads
from services.scoring import score_lead
from services.ai_client import GrokUnavailableError
from services.outreach import generate_outreach_message
from agents.audit_agent import AuditAgent
from agents.sales_agent import SalesAgent

logger = logging.getLogger(__name__)

(
    BUSINESS_NAME,
    NICHE,
    CITY,
    INSTAGRAM,
    WEBSITE,
    USES_BOOKSY,
) = range(6)


class LeadAgent:
    def __init__(self):
        self.audit_agent = AuditAgent()
        self.sales_agent = SalesAgent()

    def get_handlers(self):
        return [
            ConversationHandler(
                entry_points=[CommandHandler("addlead", self.start)],
                states={
                    BUSINESS_NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.business_name)],
                    NICHE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.niche)],
                    CITY: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.city)],
                    INSTAGRAM: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.instagram)],
                    WEBSITE: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.website)],
                    USES_BOOKSY: [MessageHandler(filters.TEXT & ~filters.COMMAND, self.uses_booksy)],
                },
                fallbacks=[CommandHandler("cancel", self.cancel)],
                name="lead_conversation",
                persistent=False,
            ),
            CommandHandler("leads", self.list_leads),
        ]

    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        context.user_data["lead_data"] = {}
        await update.message.reply_text("Please enter the business name.")
        return BUSINESS_NAME

    async def business_name(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        context.user_data["lead_data"]["business_name"] = update.message.text.strip()
        await update.message.reply_text("Enter the business niche (e.g. barbershop, restaurant).")
        return NICHE

    async def niche(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        context.user_data["lead_data"]["niche"] = update.message.text.strip()
        await update.message.reply_text("Enter the city where the business operates.")
        return CITY

    async def city(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        context.user_data["lead_data"]["city"] = update.message.text.strip()
        await update.message.reply_text("Enter the business Instagram handle or profile link.")
        return INSTAGRAM

    async def instagram(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        context.user_data["lead_data"]["instagram"] = update.message.text.strip()
        await update.message.reply_text("Enter the business website URL (or type none).")
        return WEBSITE

    async def website(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        website = update.message.text.strip()
        context.user_data["lead_data"]["website"] = website
        await update.message.reply_text("Does the business use Booksy? Reply yes or no.")
        return USES_BOOKSY

    async def uses_booksy(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        answer = update.message.text.strip().lower()
        if answer not in {"yes", "no"}:
            await update.message.reply_text("Please reply with yes or no.")
            return USES_BOOKSY

        context.user_data["lead_data"]["uses_booksy"] = answer
        lead_data = context.user_data["lead_data"]

        scoring_result = score_lead(lead_data)
        lead_data["score"] = scoring_result["score"]

        response = create_lead(lead_data)
        if getattr(response, "error", None):
            await update.message.reply_text(
                "Failed to save lead. Please try again later or check your database settings."
            )
            return ConversationHandler.END

        await update.message.reply_text(
            f"Lead saved successfully!\n"
            f"Score: {scoring_result['score']} ({scoring_result['category']})\n"
            f"Details: {scoring_result['explanation']}"
        )

        await self._run_ai_pipeline(update, lead_data)

        return ConversationHandler.END

    async def _run_ai_pipeline(self, update: Update, lead_data: dict):
        """Runs audit -> sales -> outreach generation for a freshly saved lead
        and posts each result to the chat. Degrades gracefully if Grok isn't
        configured or a step fails -- the lead is already saved by this point."""
        if not GROK_API_KEY:
            await update.message.reply_text(
                "AI insights skipped: GROK_API_KEY is not configured."
            )
            return

        await update.message.reply_text("Generating AI audit, sales strategy and outreach message...")

        try:
            audit_result = await self.audit_agent.run(lead_data)
            await update.message.reply_text(f"Audit Summary:\n{audit_result}")

            sales_result = await self.sales_agent.run(lead_data, audit_result)
            await update.message.reply_text(f"Sales Strategy:\n{sales_result}")

            outreach_message = await generate_outreach_message(lead_data, audit_result)
            await update.message.reply_text(f"Outreach Message (PL, Instagram DM):\n{outreach_message}")
        except GrokUnavailableError:
            await update.message.reply_text("AI insights unavailable: Grok is not configured.")
        except Exception:
            logger.exception("AI pipeline failed for lead %s", lead_data.get("business_name"))
            await update.message.reply_text(
                "AI insights failed to generate, but the lead was saved successfully."
            )

    async def list_leads(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        response = get_latest_leads(limit=10)
        if getattr(response, "error", None):
            await update.message.reply_text(
                "Unable to fetch leads right now. Please try again later."
            )
            return

        leads = getattr(response, "data", []) or []
        if not leads:
            await update.message.reply_text("No leads found.")
            return

        lines = []
        for lead in leads:
            lines.append(
                f"{lead.get('business_name', 'Unknown')} - {lead.get('niche', 'Unknown')} - {lead.get('city', 'Unknown')} - Score: {lead.get('score', 'N/A')}"
            )

        await update.message.reply_text("\n".join(lines))

    async def cancel(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text("Lead creation canceled.")
        return ConversationHandler.END
