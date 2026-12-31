# AI Savings

Fixture-first MCP coupon lookup prototype. It serves one read-only tool,
`find_coupons`, backed by PostgreSQL snapshots and explicit source/merchant
policy. The committed data is fictional and not redeemable.

## Quick Start

Prerequisites: Python 3.12, `uv`, Docker and Docker Compose.

```sh
cp .env.example .env
uv sync --locked
docker compose up -d postgres
uv run python -m savings.cli migrate
uv run python -m savings.cli import-snapshot --path fixtures/snapshot --revision fixture-v1 --mode fixture --dry-run
uv run python -m savings.cli import-snapshot --path fixtures/snapshot --revision fixture-v1 --mode fixture --activate
uv run python -m savings.cli status
uv run python -m savings.cli serve
```

In another shell:

```sh
curl -fsS http://127.0.0.1:8000/healthz
curl -fsS http://127.0.0.1:8000/readyz
uv run pytest -q
uv run ruff check .
uv run ruff format --check .
```

## MCP

Local development runs the Streamable HTTP endpoint at `/mcp`:

```sh
uv run python -m savings.cli serve
npx @modelcontextprotocol/inspector
```

Use the Inspector against `http://127.0.0.1:8000/mcp`. Remote host setup and
deployment notes live in [docs/host-setup.md](docs/host-setup.md).

## Data Policy

The repository only includes fictional fixtures. Do not download or import
third-party coupon snapshots unless source rights, merchant scope and operator
approval are documented in policy files. Approved data activation is a separate
gate and is intentionally not automated.

## License

Released under the [MIT License](LICENSE).
