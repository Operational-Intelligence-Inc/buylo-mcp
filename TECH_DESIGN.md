# AI Savings - Executable Technical Design

The full MVP contract was provided by Patrick on 2026-12-23. Implementation in
this repository follows the ordered phases from section 15:

- P0: scaffold Python/uv/PostgreSQL project, config, migrations, CI shape.
- P1: fixture-first snapshot importer, policy gate, activation and rollback.
- P2: resolver, eligibility/ranking and typed service output.
- P3: read-only MCP tool and health/readiness endpoints.
- P4: deployment/evaluation scaffolding only; no claims of host invocation.
- P5: gated real data import only after explicit authorization.

Important constraints carried into code and docs:

- `DATA_MODE=fixture` is the default and only mode with committed data.
- Fixtures are fictional `.test` merchants and non-redeemable codes.
- No third-party coupon data, scrapers, affiliate links, checkout actions,
  cashback, accounts or external calls in the serving path.
- Source and merchant policies are default-deny.
- Tool output must disclose uncertainty and fixture status.

This file is intentionally a compact local copy of the contract. The pasted
source prompt remains the authoritative design intent for this implementation.
