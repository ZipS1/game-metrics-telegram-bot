import os

from telegram.ext import Application, MessageHandler, filters

from src.api.handlers import handle_message
from src.api.middleware import log_incoming_messages


def setup_application() -> Application:
    """Register message handlers with the application."""
    application = Application.builder().token(os.getenv("BOT_API_KEY")).build()

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, log_incoming_messages), group=0
    )
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message), group=1
    )

    return application
