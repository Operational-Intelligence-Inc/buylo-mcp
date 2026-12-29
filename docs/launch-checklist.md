# Launch Checklist

## Checked Locally

- [x] Fresh DB migrates.
- [x] Fixture dry-run import succeeds.
- [x] Fixture activated import succeeds.
- [x] Seed is idempotent.
- [x] Unit tests pass.
- [x] Integration tests pass against local Postgres.
- [x] Ruff check passes.
- [x] Ruff format check passes.
- [x] Mypy passes.
- [x] MCP SDK client lists exactly one tool over Streamable HTTP locally.
- [x] MCP SDK client call returns fixture warning and typed output.
- [ ] MCP Inspector lists exactly two tools.
- [ ] MCP Inspector call returns fixture warning and typed output.

## Current Blockers

- Local Docker daemon returned a 500 while resolving `postgres:16-alpine`.
  E2E was completed with Homebrew PostgreSQL 16 on `127.0.0.1:5432` instead.

## Not Yet Cleared

- [ ] HTTPS deployment smoke.
- [ ] ChatGPT host connection.
- [ ] Claude host connection.
- [ ] Host invocation benchmark.
- [ ] Source rights review for any real coupon data.
- [ ] Merchant policy review for approved mode.
- [ ] Privacy/support public review.
- [ ] Real consumer beta approval.
