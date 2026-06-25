.PHONY: install replay mcp test lint

install:
	poetry install

replay:
	poetry run python scripts/replay.py --n $(N)

mcp:
	poetry run python -m unitybridge.mcp_server

test:
	poetry run pytest -q

lint:
	poetry run ruff check src tests && poetry run mypy src
