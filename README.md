# Hello World

A friendly Hello World program with a personalized greeting and current date/time. This project follows common professional Python standards: type hints, docstrings, tests, and automated formatting/linting.

## Setup

1. **Clone and enter the project** (if from GitHub):
   ```bash
   git clone https://github.com/sujinkangpark/hello-world-prof.git
   cd hello-world-prof
   ```

2. **Create and activate a virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate   # macOS/Linux
   # Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Install dev dependencies** (for testing and code quality):
   ```bash
   pip install -r requirements-dev.txt
   ```

## Run

```bash
python hello_world.py
```

You'll be prompted for your name, then see a greeting and the current date and time.

## Development

### Tests

```bash
pytest
```

Run with verbose output:

```bash
pytest -v
```

### Code style

- **Format** with [Black](https://github.com/psf/black):
  ```bash
  black .
  ```
- **Lint** with [Ruff](https://github.com/astral-sh/ruff):
  ```bash
  ruff check .
  ```

Configuration for Black and Ruff is in `pyproject.toml`.

### Project layout

- `hello_world.py` — main script (entry point and logic)
- `tests/` — pytest tests
- `pyproject.toml` — project metadata and tool config
- `requirements.txt` — runtime dependencies
- `requirements-dev.txt` — dev tools (pytest, black, ruff)

## License

Use and adapt as you like.
