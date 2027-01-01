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

## Monitoring and Alerts

GitHub Actions runs `.github/workflows/uptime.yml` every 10 minutes. It checks
`https://mcp.getbuylo.com/readyz`, which covers the web process, database
connectivity and active dataset availability. On failure, the workflow opens or
updates one GitHub issue titled:

```text
[ops-alert] BuyLo production monitoring is failing
```

Alert recipient: repository maintainers and watchers receive the GitHub issue
and workflow-failure notifications. To assign a specific on-call GitHub user,
set the repository variable `ALERT_GITHUB_ASSIGNEES` to a comma-separated list of
GitHub usernames.

If repository secret `OPS_TOKEN` is set to the same value as the production
service's `OPS_TOKEN`, the workflow also checks
`https://mcp.getbuylo.com/ops/analytics?days=1` and alerts when the tool-call
error rate exceeds 5% with at least 20 calls in the window.

To test the outage alert path without breaking production, manually run the
`uptime` workflow with:

```text
readyz_url=https://mcp.getbuylo.com/__outage-test
create_alert_issue=true
```

That should create or update the ops-alert issue. Run it again with the default
readyz URL after the test; a healthy check closes the alert issue.

## Operational Analytics

Each `find_coupons` call writes aggregate product analytics to Postgres when
`ANALYTICS_ENABLED=true`. The analytics tables store status, duration, matched
merchant information, offer counts and redacted error type; they do not store
prompts, coupon codes, offer descriptions, user IDs, conversation IDs or IP
addresses.

Each successful `report_result` call increments `coupon_report_daily` by mode,
merchant, normalized known code key and day. These counts are aggregate feedback
only; they do not affect ranking yet and should not be treated as validated
redemption data.

From production Railway SSH:

```sh
cd /app
/app/.venv/bin/python -m savings.cli analytics --days 7 --top-limit 20
```

From an environment with the ops token:

```sh
curl -fsS https://mcp.getbuylo.com/ops/analytics?days=7 \
  -H "Authorization: Bearer $OPS_TOKEN"
```

The output includes daily `calls`, `errors`, `empty_result_calls`,
`offers_returned`, average and p95 duration, plus the top aggregate requested
stores that produced no offers. Use that list to guide alias, merchant policy
and data-coverage work; do not treat it as user identity or conversation
history.

## Failure Handling

### Outage

1. Open the failed GitHub Actions run linked from the ops-alert issue.
2. Check `curl -fsS https://mcp.getbuylo.com/healthz` and
   `curl -fsS https://mcp.getbuylo.com/readyz`.
3. If `/healthz` fails, inspect the Railway `web` service deployment status and
   recent deploy logs. Roll back the web deployment if the latest deploy caused
   the failure.
4. If `/healthz` passes but `/readyz` fails, check Railway Postgres health,
   `DATA_MODE`, `APPROVED_POLICY_SOURCE`, and the active snapshot with
   `/app/.venv/bin/python -m savings.cli status`.
5. Do not serve fixture or stale data as a quick fix. Restore DB connectivity or
   activate a permitted ready snapshot.
6. After recovery, confirm `/readyz` returns `ready: true` and rerun the uptime
   workflow with the default URL so the alert issue closes.

### High Error Rate

1. Run `savings analytics --days 1` in the production container.
2. Check the latest Railway deploy and recent application logs for exceptions.
3. If errors started after a deploy, roll back the web service first.
4. If errors are data-specific, inspect `top_no_code_requests`, active snapshot
   age, and merchant policy. Fix aliases/policy/data through reviewed changes;
   do not relax policy just to reduce empty results.

### Import Failure

Leave the active snapshot untouched, inspect the redacted import summary, fix the
input or policy, and rerun dry-run before activation.

### Bad Data

Disable the affected source, merchant or offer via policy before serving again.
Rollback may only activate a prior ready snapshot if current rights and policy
still permit it.

### Bad Deploy

Use Railway's deployment rollback for the `web` service. Then verify `/healthz`,
`/readyz`, `/status`, one MCP lookup, and `savings analytics --days 1`.
