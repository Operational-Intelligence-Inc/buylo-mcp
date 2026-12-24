.PHONY: setup db migrate seed run test lint ci smoke

setup:
	uv sync --locked

db:
	docker compose up -d postgres

migrate:
	uv run python -m savings.cli migrate

seed:
	uv run python -m savings.cli import-snapshot --path fixtures/snapshot --revision fixture-v1 --mode fixture --activate

run:
	uv run python -m savings.cli serve

test:
	uv run pytest -q

lint:
	uv run ruff check .
	uv run ruff format --check .
	uv run mypy src

ci: lint test

smoke:
	curl -fsS http://127.0.0.1:8000/healthz
	curl -fsS http://127.0.0.1:8000/readyz
