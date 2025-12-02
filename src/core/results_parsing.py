import logging
import re
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

DEFAULT_POINTS_DIVIDER = 5


class ParseResult(Enum):
    NOT_A_RESULTS_MESSAGE = "parse_result_not_a_results_message"
    PARSE_ERROR = "parse_result_parse_error"
    PARSED_SUCCESSFULLY = "parse_result_parsed_successfully"


async def try_parse_message(
    message_text: str,
) -> tuple[ParseResult, str | None, str | None, str | None]:
    if not message_text.endswith("#results"):
        return ParseResult.NOT_A_RESULTS_MESSAGE, None, None, None

    lines = message_text.strip().split("\n")

    # Extract game name
    game_name = None
    game_date = None

    for line in lines:
        if line.startswith("Игра:"):
            game_name = line.replace("Игра:", "").strip()
        elif line.startswith("Дата:"):
            game_date_str = line.replace("Дата:", "").strip()
            try:
                game_date = datetime.strptime(game_date_str, "%d.%m.%Y").isoformat()
            except ValueError:
                logger.error(f"Invalid date format: {game_date_str}")
                return ParseResult.PARSE_ERROR, None, None, None

    if not game_name or not game_date:
        logger.error("Missing game name or date")
        return ParseResult.PARSE_ERROR, None, None, None

    # Determine points divider
    points_divider = DEFAULT_POINTS_DIVIDER
    divider_pattern = r"1\s*рубль\s*=\s*(\d+)\s*очк(о|а|и|ов|у|ам)\b"
    for line in lines:
        match = re.search(divider_pattern, line)
        if match:
            points_divider = int(match.group(1))
            logger.info(f"Custom divider found: {points_divider}")
            break

    # Parse results
    results: dict[str, dict[str, float]] = {}
    results_lines = lines[2:]

    for line in results_lines:
        # Pattern: alias -> alias points (optional stuff)
        match = re.match(r"(\w+)\s*->\s*(\w+)\s+(\d+(?:\.\d+)?)", line.strip())
        if match:
            from_player = match.group(1).lower()
            to_player = match.group(2).lower()
            points = float(match.group(3))
            rubles = points / points_divider

            if from_player not in results:
                results[from_player] = {}

            results[from_player][to_player] = round(rubles, 2)

    # Send results
    import json

    msg1 = f"✅ Parsed game name: {game_name}"
    msg2 = f"✅ Parsed game date: {game_date}"
    msg3 = json.dumps(results, indent=2, ensure_ascii=False)
    logger.info(f"Successfully parsed message. Game: {game_name}, Date: {game_date}")
    return ParseResult.PARSED_SUCCESSFULLY, msg1, msg2, msg3
