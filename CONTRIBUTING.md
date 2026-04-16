# Contributing

Thanks for helping improve **progbar**.

## Setup

Install [uv](https://docs.astral.sh/uv/) and clone the repository:

```bash
git clone https://github.com/yourusername/progbar.git
cd progbar
uv sync
```

This creates a virtual environment (`.venv`) and installs the package in editable mode with dev dependencies.

## Commands

```bash
uv run pytest
uv run ruff check src tests
uv run ruff format src tests
```

## Pull requests

- Keep changes focused on a single concern.
- Add or update tests for behavior changes.
- Run `uv run pytest` and `uv run ruff check` before submitting.

## Code style

- Python 3.10+ typing where it helps readability.
- Prefer small, composable functions and the existing animation/registry patterns.
