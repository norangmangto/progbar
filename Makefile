.PHONY: init test

init:
	uv venv
	uv sync

test:
	uv run ty check src
	uv run pytest
