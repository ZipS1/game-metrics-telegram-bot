import logging
import os

from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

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


async def get_chat_id(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Print the chat ID (temporary for getting the ID)."""
    logger.info(f"Chat ID: {update.message.chat_id}")
    await update.message.reply_text(f"Your chat ID is: {update.message.chat_id}")


def main() -> None:
    load_environment()

    application = Application.builder().token(os.getenv("BOT_API_KEY")).build()
    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, get_chat_id)
    )
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
