import logging
import os

from telegram import Update
from telegram.ext import (
    Application,
    ContextTypes,
    MessageHandler,
    filters,
)

try:
    from dotenv import load_dotenv

    is_dev_deps_missing = False
except ImportError:
    is_dev_deps_missing = True


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)

logger = logging.getLogger(__name__)


def load_environment() -> None:
    """Load environment variables from .env file in non-production environments."""
    is_production = os.getenv("ENVIRONMENT") == "production"

    if is_production:
        logger.info("Running in production mode - using system environment variables")
        return

    if is_dev_deps_missing:
        raise ImportError(
            "Development dependencies are not installed. "
            "Please run: poetry install --with dev"
        )

    load_dotenv()
    logger.info("Loaded environment variables from .env file (local development)")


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


async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Main business logic handler - responds with Hello World to any message."""
    await update.message.reply_text("Hello World")


def setup_handlers(application: Application) -> None:
    """Register message handlers with the application.

    Sets up handler groups in execution order:
    - Group 0: Logging middleware
    - Group 1: Main business logic
    """
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, log_incoming_messages), group=0
    )
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, handle_message), group=1
    )


def main() -> None:
    load_environment()
    application = Application.builder().token(os.getenv("BOT_API_KEY")).build()
    setup_handlers(application)
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
