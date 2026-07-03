import logging

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
)
logger = logging.getLogger(__name__)

from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

from config import TELEGRAM_TOKEN
from agents.lead_agent import LeadAgent

lead_agent = LeadAgent()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("PageSpark AI OS Online")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    commands = [
        "/start - show bot status",
        "/help - list available commands",
        "/addlead - capture a new lead",
        "/leads - show latest leads",
    ]
    await update.message.reply_text("\n".join(commands))


def main() -> None:
    application = ApplicationBuilder().token(TELEGRAM_TOKEN).build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))

    for handler in lead_agent.get_handlers():
        application.add_handler(handler)

    logger.info("Starting PageSpark AI OS bot...")
    application.run_polling()


if __name__ == "__main__":
    main()
