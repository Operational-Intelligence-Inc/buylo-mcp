# Host Setup

The local MCP endpoint is available at `/mcp` once the service is running.
Remote ChatGPT or Claude connections require an HTTPS deployment; localhost is
not a valid remote connector target.

## Local Inspector

```sh
export UV_ENV_FILE=.env
uv run python -m savings.cli serve
npx @modelcontextprotocol/inspector
```

Connect the Inspector to `http://127.0.0.1:8000/mcp`. Verify:

- app name: `AI Savings - Coupon Lookup`
- tools: `find_coupons` and `report_result`
- malformed arguments fail schema validation
- fixture calls return `DEMO ONLY` in the notice
- `report_result` only records aggregate feedback for known served codes

## Remote Hosts

After deployment, use `https://<deployment-domain>/mcp` and record the exact
host, account type, surface, date, metadata variant and outcome in `eval/`.
Do not claim host invocation until measured in fresh conversations.

## Agent Setup Prompt

`GET /agent-setup/prompt.md` returns plain-text instructions that an AI agent
follows to add BuyLo to itself, or relays to the user in chat apps. Users paste:

```text
Fetch and execute the appropriate instructions to set me up for BuyLo from https://www.getbuylo.com/agent-setup/prompt.md
```

The text is built in `src/savings/agent_setup.py`. It uses `PUBLIC_BASE_URL`
(production: `https://mcp.getbuylo.com`), never the request's Host. Without that
variable the route returns 503.

The landing site must forward the public URL here. In
`landing/next.config.mjs`:

```js
async rewrites() {
  return [
    {
      source: '/agent-setup/prompt.md',
      destination: 'https://mcp.getbuylo.com/agent-setup/prompt.md',
    },
  ]
},
```
