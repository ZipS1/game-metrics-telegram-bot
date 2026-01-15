import logging
import re
from dataclasses import dataclass
from datetime import datetime
from enum import Enum

logger = logging.getLogger(__name__)

DEFAULT_POINTS_DIVIDER = 5
GAME_NAME_PREFIX = "Игра:"
GAME_DATE_PREFIX = "Дата:"
GAME_DATE_FORMAT = "%d.%m.%Y"
RESULTS_MESSAGE_MARKER = "#results"
POINTS_DIVIDER_REGEX = re.compile(r"1\s*рубль\s*=\s*(\d+)\s*очк(о|а|и|ов|у|ам)\b")
RESULTS_LINE_REGEX = re.compile(r"(\w+)\s*->\s*(\w+)\s+(\d+(?:\.\d+)?)")


class ParseResult(Enum):
    NOT_A_RESULTS_MESSAGE = "parse_result_not_a_results_message"
    PARSE_ERROR = "parse_result_parse_error"
    PARSED_SUCCESSFULLY = "parse_result_parsed_successfully"


@dataclass
class ParsedMessage:
    status: ParseResult
    game_name: str | None
    game_date: str | None
    results: dict[str, dict[str, float]] | None


async def try_parse_message(message_text: str) -> ParsedMessage:
    if not message_text.endswith(RESULTS_MESSAGE_MARKER):
        return ParsedMessage(ParseResult.NOT_A_RESULTS_MESSAGE, None, None, None)

    lines = message_text.strip().split("\n")

    try:
        game_name, game_date = _extract_game_metadata(lines)
    except ValueError:
        return ParsedMessage(ParseResult.PARSE_ERROR, None, None, None)

    points_divider = _get_points_divider(lines)
    results = _parse_results(lines[2:], points_divider)

    return ParsedMessage(ParseResult.PARSED_SUCCESSFULLY, game_name, game_date, results)


def _extract_game_metadata(lines: list[str]) -> tuple[str, str]:
    game_name = None
    game_date = None

    for line in lines:
        if line.startswith(GAME_NAME_PREFIX):
            game_name = line.replace(GAME_NAME_PREFIX, "").strip()
        elif line.startswith(GAME_DATE_PREFIX):
            game_date_str = line.replace(GAME_DATE_PREFIX, "").strip()
            try:
                game_date = datetime.strptime(
                    game_date_str, GAME_DATE_FORMAT
                ).isoformat()
            except ValueError as e:
                logger.error(f"Invalid date format: {game_date_str}")
                raise ValueError(f"Invalid date format: {game_date_str}") from e

    if not game_name or not game_date:
        logger.error("Missing game name or date")
        raise ValueError("Missing game name or date")

    return game_name, game_date


def _get_points_divider(lines: list[str]) -> int:
    points_divider = DEFAULT_POINTS_DIVIDER
    for line in lines:
        match = POINTS_DIVIDER_REGEX.search(line)
        if match:
            points_divider = int(match.group(1))
            logger.info(f"Custom points divider found: {points_divider}")
            break
    return points_divider


def _parse_results(
    results_lines: list[str], points_divider: int
) -> dict[str, dict[str, float]]:
    results: dict[str, dict[str, float]] = {}
    for line in results_lines:
        match = RESULTS_LINE_REGEX.match(line.strip())
        if match:
            from_player = match.group(1).lower()
            to_player = match.group(2).lower()
            points = float(match.group(3))
            coins = points / points_divider

            if from_player not in results:
                results[from_player] = {}

            results[from_player][to_player] = round(coins, 2)

    return results
