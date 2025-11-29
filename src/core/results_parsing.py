import logging

logger = logging.getLogger(__name__)


async def try_parse_message(message_text: str) -> bool:
    if not message_text.endswith("#results"):
        return False

    return True
