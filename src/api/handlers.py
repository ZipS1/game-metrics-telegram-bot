import logging
import os

from telegram import Update
from telegram.ext import ContextTypes

from src.core.message_parsing import try_parse_message

logger = logging.getLogger(__name__)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Main business logic handler - responds with Hello World to any message."""

    results_chat_id = int(os.getenv("RESULTS_CHAT_ID"))

    if update.message.chat_id != results_chat_id:
        logger.debug(
            f"Got message from non results chat. Results chat ID is: {results_chat_id}, "  # noqa: E501
            f"actual chat ID: {update.message.chat_id}"
        )
        return

    if not await try_parse_message(update.message.text):
        logger.debug(
            "There was a message in results chat, but it is not something that should be parsed"  # noqa: E501
        )
        return
