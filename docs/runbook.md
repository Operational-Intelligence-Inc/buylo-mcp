# Runbook

## Import Fixture Data

```sh
uv run python -m savings.cli import-snapshot --path fixtures/snapshot --revision fixture-v1 --mode fixture --dry-run
uv run python -m savings.cli import-snapshot --path fixtures/snapshot --revision fixture-v1 --mode fixture --activate
```

## Approved Snapshot Procedure

Only after written clearance, an operator may copy an authorized pinned data
tree into `authorized-data/` and run:

```sh
uv run python -m savings.cli import-snapshot --path authorized-data/<snapshot> --revision <commit-sha> --mode approved --dry-run
uv run python -m savings.cli import-snapshot --path authorized-data/<snapshot> --revision <commit-sha> --mode approved --activate
```

No default downloader is provided.

## Failure Handling

- Import failure: leave active snapshot untouched, fix input/policy, rerun.
- Bad snapshot: activate a prior ready snapshot only if current policy permits it.
- DB outage: readiness should fail and tool calls should return an error.
- Unsafe coupon: disable source, merchant or offer via policy before serving again.
