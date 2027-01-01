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
- [x] MCP SDK client lists `find_coupons` and `report_result` over Streamable HTTP locally.
- [x] MCP SDK client `find_coupons` call returns fixture warning and typed output.
- [x] MCP SDK client `report_result` call records a known fixture code and refuses an unknown code.
- [ ] MCP Inspector lists both tools.
- [ ] MCP Inspector call returns fixture warning and typed output.

## Current Blockers

- MCP Inspector manual verification is still unchecked. Local SDK transport
  verification passed against Docker Compose Postgres on `127.0.0.1:54329`.

## Not Yet Cleared

- [ ] HTTPS deployment smoke.
- [ ] ChatGPT host connection.
- [ ] Claude host connection.
- [ ] Host invocation benchmark.
- [ ] Source rights review for any real coupon data.
- [ ] Merchant policy review for approved mode.
- [ ] Privacy/support public review.
- [ ] Real consumer beta approval.
