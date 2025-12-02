# ruff: noqa: ANN201
import pytest


@pytest.fixture
def valid_message():
    """Valid game results message"""
    return """Игра: Chess Tournament
Дата: 15.12.2024
1 рубль = 10 очков
alice -> bob 100
bob -> charlie 50.5
charlie -> alice 25
#results"""


@pytest.fixture
def invalid_date_message():
    """Message with invalid date format"""
    return """Игра: Tournament
Дата: invalid-date
#results"""


@pytest.fixture
def missing_fields_message():
    """Message missing game name"""
    return """Дата: 15.12.2024
#results"""


@pytest.fixture
def no_results_marker_message():
    """Message without #results marker"""
    return """Игра: Chess
Дата: 15.12.2024"""


@pytest.fixture
def custom_divider_message():
    """Message with custom points divider"""
    return """Игра: Poker
Дата: 20.12.2024
1 рубль = 7 очков
player1 -> player2 140
#results"""
