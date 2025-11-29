import logging

from telegram import Update
from telegram.ext import ContextTypes

logger = logging.getLogger(__name__)


async def log_incoming_messages(
    update: Update, context: ContextTypes.DEFAULT_TYPE
) -> None:
    """Middleware that logs incoming message metadata with detailed information."""
    if update.message:
        logger.info(
            f"Received message: chat_id={update.message.chat_id} "
            f"message_id={update.message.message_id} text='{update.message.text}'"
        )
    elif update.callback_query:
        logger.info(
            f"Received callback: callback_query_id={update.callback_query.id} "
            f"chat_id={update.callback_query.message.chat_id} "
            f"callback_data='{update.callback_query.data}'"
        )
    elif update.edited_message:
        logger.info(
            f"Received edited message: chat_id={update.edited_message.chat_id} "
            f"message_id={update.edited_message.message_id} text='{update.edited_message.text}'"  # noqa: E501
        )
    elif update.channel_post:
        logger.info(
            f"Received channel post: channel_id={update.channel_post.chat_id} "
            f"message_id={update.channel_post.message_id} text='{update.channel_post.text}'"  # noqa: E501
        )
    else:
        update_data = {
            "type": type(update).__name__,
            "update_id": update.update_id,
        }
        logger.warning(f"Unknown update received: {update_data}")
