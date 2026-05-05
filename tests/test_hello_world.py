"""Tests for the hello_world module."""

from datetime import datetime
from unittest.mock import patch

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


@patch("hello_world.input", return_value="Sujin")
@patch("hello_world.print")
def test_main(mock_print: object, mock_input: object) -> None:
    """main() prints greeting, asks name, and shows date/time."""
    hello_world.main()
    mock_input.assert_called_once_with("What's your name? ")
    # Check that key outputs were printed
    calls = [str(c) for c in mock_print.call_args_list]
    assert any("Hello, World!" in c for c in calls)
    assert any("Nice to meet you, Sujin!" in c for c in calls)
    assert any("Happy coding!" in c for c in calls)
