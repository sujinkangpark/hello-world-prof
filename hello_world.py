"""
Hello World — A friendly greeting program with personalized output and current date/time.

This module is intended as a beginner-friendly example and follows common
professional Python conventions (PEP 8, type hints, docstrings).
"""

from datetime import datetime


def get_greeting(name: str) -> str:
    """Return a personalized greeting for the given name."""
    return f"Nice to meet you, {name}! 👋"


def get_current_datetime_str() -> str:
    """Return the current date and time formatted for display."""
    now = datetime.now()
    date_str = now.strftime("%A, %B %d, %Y")
    time_str = now.strftime("%I:%M %p")
    return f"{date_str} at {time_str}"


def main() -> None:
    """Run the main program: print greeting, ask for name, show date/time."""
    print("Hello, World!")
    print()

    name = input("What's your name? ")
    print(get_greeting(name))
    print()

    print(f"By the way, it's currently {get_current_datetime_str()}.")
    print()
    print("Happy coding! 🚀")


if __name__ == "__main__":
    main()
