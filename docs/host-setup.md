# Host Setup

The local MCP endpoint is available at `/mcp` once the service is running.
Remote ChatGPT or Claude connections require an HTTPS deployment; localhost is
not a valid remote connector target.

## Local Inspector

```sh
uv run python -m savings.cli serve
npx @modelcontextprotocol/inspector
```

Connect the Inspector to `http://127.0.0.1:8000/mcp`. Verify:

- app name: `AI Savings - Coupon Lookup`
- exactly one tool: `find_coupons`
- malformed arguments fail schema validation
- fixture calls return `DEMO ONLY` in the notice

## Remote Hosts

After deployment, use `https://<deployment-domain>/mcp` and record the exact
host, account type, surface, date, metadata variant and outcome in `eval/`.
Do not claim host invocation until measured in fresh conversations.
