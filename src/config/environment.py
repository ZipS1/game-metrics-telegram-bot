import logging
import os
import re

try:
    from dotenv import load_dotenv

    is_dev_deps_missing = False
except ImportError:
    is_dev_deps_missing = True


def _configure_logger(is_production: bool) -> logging.Logger:
    """Configure logger with appropriate level based on environment."""
    log_level = logging.INFO if is_production else logging.DEBUG

    logging.basicConfig(
        level=log_level,
        format="%(asctime)s [%(levelname)s] %(message)s",
        datefmt="%Y-%m-%dT%H:%M:%S",
    )

    return logging.getLogger(__name__)


def _is_valid_telegram_api_key(api_key: str) -> bool:
    """Validate Telegram bot API key format: <bot_id>:<token>."""
    pattern = r"^\d+:[A-Za-z0-9_-]+$"
    return bool(re.match(pattern, api_key))


def _is_valid_chat_id(chat_id_str: str) -> bool:
    """Validate chat ID format: should be a negative integer."""
    try:
        chat_id = int(chat_id_str)
        return chat_id < 0
    except ValueError:
        return False


def _validate_required_env_vars(logger: logging.Logger) -> None:
    """Validate all required environment variables are set and valid.

    Raises SystemExit if validation fails.
    """
    environment = os.getenv("ENVIRONMENT")
    bot_api_key = os.getenv("BOT_API_KEY")
    admin_chat_id = os.getenv("ADMIN_CHAT_ID")
    results_chat_id = os.getenv("RESULTS_CHAT_ID")

    errors = []

    # Validate ENVIRONMENT
    if not environment:
        errors.append("ENVIRONMENT variable is not set")

    # Validate BOT_API_KEY
    if not bot_api_key:
        errors.append("BOT_API_KEY variable is not set")
    elif not _is_valid_telegram_api_key(bot_api_key):
        errors.append(
            f"BOT_API_KEY format is invalid. Expected format: '<bot_id>:<token>'. "
            f"Got: '{bot_api_key}'"
        )

    # Validate ADMIN_CHAT_ID
    if not admin_chat_id:
        errors.append("ADMIN_CHAT_ID variable is not set")
    elif not _is_valid_chat_id(admin_chat_id):
        errors.append(
            f"ADMIN_CHAT_ID must be a negative integer. Got: '{admin_chat_id}'"
        )

    # Validate RESULTS_CHAT_ID
    if not results_chat_id:
        errors.append("RESULTS_CHAT_ID variable is not set")
    elif not _is_valid_chat_id(results_chat_id):
        errors.append(
            f"RESULTS_CHAT_ID must be a negative integer. Got: '{results_chat_id}'"
        )

    if errors:
        error_message = "Environment validation failed:\n" + "\n".join(
            f"  - {err}" for err in errors
        )
        logger.fatal(error_message)
        raise SystemExit(1)


def setup_environment() -> None:
    """Load environment variables from .env file in non-production environments."""
    is_production = os.getenv("ENVIRONMENT") == "production"
    logger = _configure_logger(is_production)

    mode = "production (using system environment variables)"
    if not is_production:
        mode = "development (using .env file)"
        if is_dev_deps_missing:
            raise ImportError(
                "Development dependencies are not installed. "
                "Please run: poetry install --with dev"
            )
        load_dotenv()
    logger.info(f"Running in {mode}")

    _validate_required_env_vars(logger)
    logger.info("Environment validation successful")
