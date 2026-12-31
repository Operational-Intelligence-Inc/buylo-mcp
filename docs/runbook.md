# Runbook

For local commands, first run `export UV_ENV_FILE=.env` so `uv` loads your settings.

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
uv run python -m savings.cli status --mode approved
```

No default downloader is provided. The expected open-coupons data tree shape is:

```text
authorized-data/<snapshot>/
  index.json
  shards/
    0.json
    ...
```

For a bounded production smoke seed, use the operator script with an explicit
sample limit. This generates a sampled snapshot and matching policy files under
`/tmp`, runs the importer, and activates the approved snapshot once:

```sh
python scripts/seed_open_coupons.py \
  --download \
  --sample-limit 10000 \
  --dry-run \
  --import-db \
  --activate \
  --acknowledge-third-party-data
```

For a full approved snapshot, omit `--sample-limit` only after policy and rights
review:

```sh
python scripts/seed_open_coupons.py \
  --download \
  --dry-run \
  --import-db \
  --activate \
  --acknowledge-third-party-data
```

Production currently uses Railway private networking for Postgres, so approved
imports must run from an environment that can resolve the private database host:

```sh
python -m savings.cli import-snapshot --path authorized-data/<snapshot> --revision <commit-sha> --mode approved --dry-run
python -m savings.cli import-snapshot --path authorized-data/<snapshot> --revision <commit-sha> --mode approved --activate
```

After activation, set the web service variables to approved mode and either
reviewed policy files or the active-snapshot policy source, then redeploy:

```sh
DATA_MODE=approved
APPROVED_POLICY_SOURCE=active_snapshot
```

`APPROVED_POLICY_SOURCE=active_snapshot` derives the serving allowlist from the
currently active approved DB snapshot. It does not import data, activate
snapshots or mutate the database during startup. To serve from durable reviewed
files instead, keep the default policy source and set:

```sh
APPROVED_POLICY_SOURCE=file
SOURCE_POLICY_PATH=<reviewed source policy path>
MERCHANT_POLICY_PATH=<reviewed merchant policy path>
ALIASES_PATH=<reviewed aliases path>
```

The generated `/tmp` policy files are suitable for an import smoke test, not for
durable approved serving after a redeploy. Before switching public serving to
approved mode, provide reviewed policy files in the image, a mounted volume or
another durable path available to the web process.

`start.sh` only runs migrations and starts the server. It never imports or
activates fixture or approved snapshots, so redeploys do not reseed coupon data.
Verify the deployed service with:

```sh
curl -fsS https://<deployment-domain>/readyz
curl -fsS https://<deployment-domain>/status
```

## Failure Handling

- Import failure: leave active snapshot untouched, fix input/policy, rerun.
- Bad snapshot: activate a prior ready snapshot only if current policy permits it.
- DB outage: readiness should fail and tool calls should return an error.
- Unsafe coupon: disable source, merchant or offer via policy before serving again.
