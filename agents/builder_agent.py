from telegram import Update
from telegram.ext import ContextTypes


class BuilderAgent:
    async def handle(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        await update.message.reply_text(
            "Builder agent: generate a website starter package for the business."
        )
