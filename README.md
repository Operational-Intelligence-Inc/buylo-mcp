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
curl -fsS http://127.0.0.1:8000/status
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

## Analytics

Tool calls record bounded product analytics in PostgreSQL when
`ANALYTICS_ENABLED=true`: status, data mode, snapshot ID, optional short
product category/country, sanitized merchant argument, resolved merchant
domain/name, resolution reason and offer counts. Analytics does not store
prompts, IPs, conversation IDs, user IDs, coupon codes, offer descriptions or
full tool results. Set `ANALYTICS_DATABASE_URL` to a writer connection if
serving uses a read-only database role; otherwise it defaults to `DATABASE_URL`.

`start.sh` runs migrations and starts the server only. Fixture and approved
snapshots must be imported and activated with explicit one-off operator commands;
redeploying the web service must not reseed or mutate coupon data.

For a one-time approved-data seed, use `scripts/seed_open_coupons.py` from an
environment with database access. A 10k-row smoke import looks like:

```sh
python scripts/seed_open_coupons.py --download --sample-limit 10000 --dry-run --import-db --activate --acknowledge-third-party-data
```

The script writes temporary snapshot and policy files under `/tmp` by default.
Serving approved data after a redeploy can use either reviewed policy files in a
durable path with `APPROVED_POLICY_SOURCE=file`, or the active approved database
snapshot with `APPROVED_POLICY_SOURCE=active_snapshot`. The database-backed
policy path does not seed data at startup; it only allows merchants and sources
already present in the active approved snapshot.

## License

Released under the [MIT License](LICENSE).
