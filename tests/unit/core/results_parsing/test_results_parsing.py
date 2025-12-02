# ruff: noqa: ANN201, ANN001
import pytest

from src.core.results_parsing import ParseResult, try_parse_message


class TestTryParseMessage:
    # Test the "not a results message" case
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_not_results_message(self, no_results_marker_message):
        result, game_name, game_date, results = await try_parse_message(
            no_results_marker_message
        )
        assert result == ParseResult.NOT_A_RESULTS_MESSAGE
        assert game_name is None
        assert game_date is None
        assert results is None

    # Test successful parsing
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_parse_successfully(self, valid_message):
        result, game_name, game_date, results = await try_parse_message(valid_message)
        assert result == ParseResult.PARSED_SUCCESSFULLY
        assert game_name == "Chess Tournament"
        assert game_date == "2024-12-15T00:00:00"
        assert results["alice"]["bob"] == 10.0
        assert results["bob"]["charlie"] == 5.05
        assert results["charlie"]["alice"] == 2.5

    # Test invalid date handling
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_invalid_date_format(self, invalid_date_message):
        result, game_name, game_date, results = await try_parse_message(
            invalid_date_message
        )
        assert result == ParseResult.PARSE_ERROR
        assert game_name is None
        assert game_date is None
        assert results is None

    # Test missing required fields
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_missing_required_fields(self, missing_fields_message):
        result, game_name, game_date, results = await try_parse_message(
            missing_fields_message
        )
        assert result == ParseResult.PARSE_ERROR

    # Test custom divider extraction
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_custom_divider_parsing(self, custom_divider_message):
        result, game_name, game_date, results = await try_parse_message(
            custom_divider_message
        )
        assert result == ParseResult.PARSED_SUCCESSFULLY
        # 140 / 7 = 20.0
        assert results["player1"]["player2"] == 20.0

    # Test various divider patterns (Russian grammar variations)
    @pytest.mark.unit
    @pytest.mark.asyncio
    @pytest.mark.parametrize(
        "divider_line,expected_divider",
        [
            ("1 рубль = 5 очков", 5),
            ("1 рубль = 10 очко", 10),
            ("1 рубль = 15 очков", 15),
            ("1 рубль=20очков", 20),  # no spaces
        ],
    )
    async def test_divider_pattern_variations(self, divider_line, expected_divider):
        message = f"""Игра: Test
Дата: 10.11.2024
{divider_line}
player1 -> player2 50
#results"""
        result, _, _, results = await try_parse_message(message)
        expected_rubles = 50 / expected_divider
        assert results["player1"]["player2"] == round(expected_rubles, 2)

    # Test case sensitivity (aliases should be lowercase)
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_player_names_case_insensitive(self):
        message = """Игра: Test
Дата: 10.11.2024
Alice -> BOB 50
bob -> CHARLIE 30
#results"""
        result, _, _, results = await try_parse_message(message)
        assert "alice" in results
        assert "bob" in results["alice"]
        assert results["bob"]["charlie"] == 6.0

    # Test edge case: empty results section
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_no_results_entries(self):
        message = """Игра: Test
Дата: 10.11.2024
#results"""
        result, game_name, game_date, results = await try_parse_message(message)
        assert result == ParseResult.PARSED_SUCCESSFULLY
        assert results == {}

    # Test edge case: malformed result lines (should be ignored)
    @pytest.mark.unit
    @pytest.mark.asyncio
    async def test_malformed_result_lines_ignored(self):
        message = """Игра: Test
Дата: 10.11.2024
invalid line format
player1 -> player2 50
another bad line
player2 -> player1 30
#results"""
        result, _, _, results = await try_parse_message(message)
        assert result == ParseResult.PARSED_SUCCESSFULLY
        # Only valid lines should be parsed
        assert len(results) == 2
