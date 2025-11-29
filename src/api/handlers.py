from telegram import Update
from telegram.ext import ContextTypes


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Main business logic handler - responds with Hello World to any message."""
    await update.message.reply_text("Hello World")
