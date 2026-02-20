"""Tests for the hello_world module."""

from datetime import datetime
from unittest.mock import patch

# Run pytest from project root so import works
import hello_world


def test_get_greeting() -> None:
    """get_greeting returns a personalized message."""
    assert hello_world.get_greeting("Alice") == "Nice to meet you, Alice! 👋"
    assert hello_world.get_greeting("Sujin") == "Nice to meet you, Sujin! 👋"


@patch("hello_world.datetime")
def test_get_current_datetime_str(mock_dt: object) -> None:
    """get_current_datetime_str returns formatted date and time."""
    mock_dt.now.return_value = datetime(2026, 2, 19, 14, 30)
    result = hello_world.get_current_datetime_str()
    assert "February 19, 2026" in result
    assert "02:30 PM" in result
