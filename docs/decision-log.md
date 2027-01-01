# Decision Log

## 2026-12-23

- Created a fixture-first Python service in `couponmaxx/` and removed the earlier static coupon tracker prototype because the MVP contract is a backend/MCP service.
- Preserved the open-coupons emitted shape only as an import format. No upstream data downloader or scraper was added.
- Chose PostgreSQL 16 in Compose and a single SQL migration with the baseline tables from the design.
- Kept committed fixtures fictional, under `.test` domains, with one denied source and one denied merchant for negative tests.
- Implemented P4 only as docs/eval/Docker scaffolding. No host invocation or remote deployment success is claimed.
- Docker Compose remained blocked by a local Docker daemon image/API 500, so
  the E2E run used Homebrew PostgreSQL 16 on `127.0.0.1:5432`.
- Verified local DB-backed E2E: migrated `savings`, imported and activated
  fixture snapshot ID 1, served `/healthz`, `/readyz` and `/mcp`, then used the
  official MCP SDK streamable HTTP client to list `find_coupons` and call happy
  path, ambiguous merchant and not-found merchant inputs.
- Fixed an E2E bug: the MCP app must run `mcp.session_manager.run()` inside the
  outer Starlette lifespan when mounted alongside health/readiness routes.

## 2027-01-01

- Implemented the first issue #4 follow-up tool, `report_result`, without
  changing coupon ranking. Outcome is an enum: `worked` or `failed`.
- `report_result` only records feedback for a merchant/code pair that resolves to
  a known currently served coupon in the active dataset. Unknown, ambiguous,
  policy-blocked, stale or unauthorized records are refused without storing
  free-form input.
- Stored feedback is daily aggregate count data in `coupon_report_daily` keyed by
  mode, merchant, code key and report date. It does not include reporter
  identity, prompts, order details or snapshot ID.
- The write path uses the analytics/writer database connection while the lookup
  validation path still uses the serving connection. App-level report rate
  limiting was deferred; rely on Railway/edge limits for now.
- Verified local Streamable HTTP MCP with the official SDK client: listed
  `find_coupons` and `report_result`, called fixture `find_coupons`, recorded a
  fixture `report_result` for `Example Shoes` / `DEMO20`, and confirmed an
  unknown code is refused.

## Deviations / Open Items

- `TECH_DESIGN.md` is a compact local contract instead of a verbatim copy of the pasted design to avoid duplicating a very large prompt in Git.
- MCP tool annotations depend on the pinned SDK exposing the expected annotation API. The first implementation registers the tool and schema via typed function arguments; Inspector validation is still required.
- Read-only DB role is created by the initial migration for local Compose. Managed deployments should provision roles with platform-specific least privilege.
