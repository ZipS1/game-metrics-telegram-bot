import logging
import os

from telegram import Update
from telegram.ext import ContextTypes

from src.core.results_parsing import ParseResult, try_parse_message

logger = logging.getLogger(__name__)


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Main business logic handler - parses poker game results."""

    results_chat_id = int(os.getenv("RESULTS_CHAT_ID"))

    if update.message.chat_id != results_chat_id:
        logger.debug(
            f"Got message from non results chat. Results chat ID is: {results_chat_id}, "  # noqa: E501
            f"actual chat ID: {update.message.chat_id}"
        )
        return

    parse_result, msg1, msg2, msg3 = await try_parse_message(update.message.text)
    if parse_result == ParseResult.NOT_A_RESULTS_MESSAGE:
        logger.debug(
            "There was a message in results chat, but it is not something that should be parsed"  # noqa: E501
        )
    elif parse_result == ParseResult.PARSE_ERROR:
        await update.message.reply_text(
            "Простите, но я не понял что тут написано. Позовите кого-нибудь разобраться, что-то пошло не так :("  # noqa: E501
        )
        logger.info("Message parse error reply was sent to results chat")
    elif parse_result == ParseResult.PARSED_SUCCESSFULLY:
        await update.message.reply_text(msg1)
        await update.message.reply_text(msg2)
        await update.message.reply_text(msg3, parse_mode="Markdown")
        logger.info("Message parsed successfully and results sent")
