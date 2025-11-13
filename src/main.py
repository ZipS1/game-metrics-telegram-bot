import os

from telegram import Update
from telegram.ext import Application, ContextTypes, MessageHandler, filters

try:
    is_dev_deps_missing = False
    from dotenv import load_dotenv
except ImportError:
    is_dev_deps_missing = True


def load_environment():
    """Load environment variables. Use .env only in local development."""
    if os.getenv("ENVIRONMENT") != "production":
        if is_dev_deps_missing:
            print(
                "Error: Development dependencies are not installed in development "
                "environment. Please run `poetry install --with dev`"
            )
        load_dotenv()
        print("Loaded environment variables from .env file (local development)")
    else:
        print("Running in production mode - using system environment variables")


async def hello_world(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Send 'hello world' response to any message."""
    await update.message.reply_text("hello world")


def main() -> None:
    load_environment()

    application = Application.builder().token(os.getenv("BOT_API_KEY")).build()

    application.add_handler(
        MessageHandler(filters.TEXT & ~filters.COMMAND, hello_world)
    )

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
