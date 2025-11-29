import logging
import os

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
