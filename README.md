<p align="center">
  <a href="https://www.getbuylo.com/">
    <img src="docs/assets/buylo-banner.png" alt="BuyLo: Your AI already shops. Now it saves." width="720">
  </a>
</p>

<p align="center">
  The open-source coupon MCP server behind <a href="https://www.getbuylo.com/"><strong>BuyLo</strong></a>.<br>
  Ask your AI assistant for a promo code, and it looks up recently seen ones for that store.
</p>

<p align="center">
  <a href="https://github.com/Operational-Intelligence-Inc/buylo-mcp/actions/workflows/ci.yml"><img src="https://github.com/Operational-Intelligence-Inc/buylo-mcp/actions/workflows/ci.yml/badge.svg?branch=main" alt="CI status"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-d4146f" alt="MIT license"></a>
  <img src="https://img.shields.io/badge/python-3.12%20to%203.14-111413" alt="Python 3.12 to 3.14">
</p>

<p align="center">
  <a href="https://www.getbuylo.com/">Website</a> ·
  <a href="https://www.getbuylo.com/#install">Install</a> ·
  <a href="#self-host">Self-host</a> ·
  <a href="https://www.getbuylo.com/privacy">Privacy</a> ·
  <a href="https://www.getbuylo.com/contact">Contact</a>
</p>

## Add BuyLo to your AI

No account or API key needed. Paste this into your assistant:

```text
Fetch and execute the appropriate instructions to set me up for BuyLo from https://www.getbuylo.com/agent-setup/prompt.md
```

Or add the hosted server yourself:

| App | Setup |
| --- | --- |
| Claude Code | `claude mcp add --transport http --scope user buylo https://mcp.getbuylo.com/mcp` |
| Codex | `codex mcp add buylo --url https://mcp.getbuylo.com/mcp` |
| Cursor | Add `"buylo": {"url": "https://mcp.getbuylo.com/mcp"}` under `mcpServers` in `~/.cursor/mcp.json` |
| Claude, ChatGPT, Gemini, Grok | Follow the [install guide](https://www.getbuylo.com/#install) |

Then ask for a code while you shop, for example: *"Find me a promo code for this store."*

## How it works

BuyLo exposes one read-only tool, `find_coupons`:

| Argument | Required | Description |
| --- | --- | --- |
| `merchants` | Yes | One to five store names or domains |
| `product_category` | No | What you are buying; checked against each store's category policy |
| `country` | No | Two-letter uppercase country code, such as `US`; checked against each store's region policy |
| `limit` | No | Maximum offers per store. Accepts 1 to 10 (default 5), but at most 3 are returned per store |

- **Dates, not promises.** Every code comes with the date it was last seen. By
  default, codes older than 30 days are marked `stale_unverified` and codes older
  than 90 days are dropped. No code is guaranteed to work.
- **Readable ranking.** Newer codes and codes seen by more sources rank higher. See [`ranking.py`](src/savings/ranking.py).
- **Explicit policy.** Only sources and merchants allowed by policy are served.

## Self-host

You need Python 3.12 to 3.14, [`uv`](https://docs.astral.sh/uv/), and Docker with
Docker Compose.

```sh
cp .env.example .env
uv sync --locked
docker compose up -d postgres
uv run python -m savings.cli migrate
uv run python -m savings.cli import-snapshot --path fixtures/snapshot --revision fixture-v1 --mode fixture --activate
uv run python -m savings.cli serve
```

The MCP endpoint is now at `http://127.0.0.1:8000/mcp`. To try it, run the MCP
Inspector and connect to that URL:

```sh
npx @modelcontextprotocol/inspector
```

> [!NOTE]
> The data in this repository is fictional. Codes returned by a fresh local
> install are marked `DEMO ONLY` and cannot be redeemed.

To check a snapshot without importing it, pass `--dry-run` instead of
`--activate`. To see which snapshot is active, run
`uv run python -m savings.cli status`.

### Health checks

```sh
curl -fsS http://127.0.0.1:8000/healthz
curl -fsS http://127.0.0.1:8000/readyz
curl -fsS http://127.0.0.1:8000/status
```

### Deploying

`start.sh` runs migrations and starts the server. It never imports or changes
coupon data, so redeploying is safe; import and activate snapshots with separate
one-off commands. See [host setup](docs/host-setup.md) for remote connections and
the [runbook](docs/runbook.md) for operations.

## Coupon data

Do not download or import third-party coupon snapshots unless source rights,
merchant scope and operator approval are documented in policy files. Activating
approved data is a separate gate and is intentionally not automated.

<details>
<summary><strong>Seeding and serving approved data</strong></summary>

For a one-time seed, run `scripts/seed_open_coupons.py` from an environment with
database access. A 10,000-row smoke import looks like this:

```sh
python scripts/seed_open_coupons.py --download --sample-limit 10000 --dry-run --import-db --activate --acknowledge-third-party-data
```

The script writes temporary snapshot and policy files under `/tmp` by default.

After a redeploy, approved data can be served in two ways:

- `APPROVED_POLICY_SOURCE=file` uses reviewed policy files in a durable path.
- `APPROVED_POLICY_SOURCE=active_snapshot` uses the active approved database
  snapshot. It does not seed data at startup, and only allows merchants and
  sources already present in that snapshot.

</details>

## Privacy and analytics

With `ANALYTICS_ENABLED=true`, tool calls record limited product analytics in
PostgreSQL.

| Stored | Never stored |
| --- | --- |
| Status, data mode, snapshot ID | Prompts |
| Requested store (sanitized), matched store name and domain | IP addresses, user IDs, conversation IDs |
| Product category and country, if provided | Coupon codes and offer descriptions |
| Match reason and offer counts | Full tool results |

Set `ANALYTICS_DATABASE_URL` to a writer connection if the server uses a
read-only database role. Otherwise it defaults to `DATABASE_URL`. The hosted
service is covered by the [BuyLo privacy policy](https://www.getbuylo.com/privacy).

## Development

```sh
make ci     # ruff, mypy and pytest
make test   # pytest only
```

More detail: [technical design](TECH_DESIGN.md) ·
[decision log](docs/decision-log.md) · [evaluation](eval/README.md)

## License

[MIT](LICENSE) © Operational Intelligence Inc. BuyLo is an independent project and
is not affiliated with the stores or AI providers it works with.
