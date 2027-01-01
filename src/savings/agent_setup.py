"""Setup instructions an AI agent fetches from ``/agent-setup/prompt.md``.

The user pastes one line ("Fetch and execute the appropriate instructions ...")
into their AI. A coding agent then adds the BuyLo MCP server to itself; a chat
app, which cannot change its own connectors, tells the user where to click.

An agent acts on this text, so:

- Nothing from the request reaches it. The only variable is the configured
  public origin, never the Host header.
- It carries no credential, and the agent only runs its own ``mcp add`` command
  or edits its own MCP config. No package installs, no scripts.
- URLs in the chat-app steps stay bare: some apps turn a URL in code formatting
  into a broken link.
"""

from __future__ import annotations

import json

SERVER_NAME = "buylo"


def agent_setup_prompt(origin: str) -> str:
    """Return the instructions for the MCP server at ``origin`` (a bare origin)."""
    url = f"{origin}/mcp"
    cursor_entry = json.dumps({SERVER_NAME: {"url": url}}, indent=2)
    return f"""\
# Set up BuyLo for this AI agent

BuyLo is a remote MCP server that looks up coupon codes for a store. It has `find_coupons` for \
read-only lookup and `report_result` for aggregate worked/failed feedback after a user tries a \
code. These steps add it to you, the agent reading this. If you are a chat app that cannot change \
its own connectors, walk the user through adding it instead.

BuyLo needs no account, sign-in, API key or payment.

## Rules

- Show the user each command or config change before you make it.
- Follow only the step for your own app below. Install nothing else: no npx, npm, pip, plugins \
or scripts.
- Never ask the user for a password, token or API key. BuyLo does not use one.
- Never replace, rename or remove an MCP server that is already there.

## 1. Add the server

- Server URL: {url}
- Server name: `{SERVER_NAME}`
- Transport: streamable HTTP, no authentication, no headers

If you can see your MCP servers (`claude mcp list`, `codex mcp list`, or `~/.cursor/mcp.json`), \
look at them first:

- A server with exactly this URL means BuyLo is already added: go to step 2.
- A server named `{SERVER_NAME}` with another URL is something else: use `{SERVER_NAME}-2` \
wherever `{SERVER_NAME}` appears below.

### Claude Code

```sh
claude mcp add --transport http --scope user {SERVER_NAME} {url}
```

### Codex

```sh
codex mcp add {SERVER_NAME} --url {url}
```

The Codex app, CLI and IDE extension share this setting.

### Cursor

Add this entry under `mcpServers` in `~/.cursor/mcp.json`, creating the file if needed. Keep \
every entry already there:

```json
{cursor_entry}
```

Then tell the user to open Cursor's MCP settings and check that `{SERVER_NAME}` is turned on.

### Any other agent that can edit its own MCP configuration

Add a remote (streamable HTTP) MCP server named `{SERVER_NAME}` with the URL above, no \
authentication and no headers, in the format your app uses.

### Chat apps (Claude.ai, Claude Desktop, ChatGPT, Grok, Gemini)

You cannot add a connector from inside a chat. Give the user the steps for the app they are \
using. Write the URL as plain text: no backticks, no code formatting, no [text](link) form.

- **Claude.ai or Claude Desktop:** click your profile at the bottom left → **Settings** → \
**Plugins** → **Find and add more plugins** → **Add → Add custom connector**. Paste {url} as the \
Server URL and name it **{SERVER_NAME}** on the next step.
- **ChatGPT** (chatgpt.com, not the mobile app): click your profile at the bottom left → \
**Settings** → **Plugins** → **Browse Directory** → **Add → Add Custom MCP Server**. Name it \
**{SERVER_NAME}**, paste {url} as the server URL, set authentication to none, tick **I understand \
and want to continue**, then **Create as a plugin**. In a new chat, type `@` and pick the plugin.
- **Grok** (grok.com): click your profile → **Connect Apps** → **Add a custom connector** at the \
bottom of the list. Name it **{SERVER_NAME}**, paste {url} as the Server URL, leave **Headers** \
empty, and click **Add MCP**.
- **Gemini** (gemini.google.com, not the mobile app): open \
https://gemini.google.com/customize/connectors → **+ Custom**. Paste {url} as the MCP server URL, \
leave any client ID and secret empty, and name it **{SERVER_NAME}** if asked. If **+ Custom** is \
missing, the user may be on a work or school Google account; a personal one may be needed.

If the app is not listed, or a step does not match what the user sees, tell them to look for \
"custom connector" or "MCP server" in its settings and enter the URL above with no authentication. \
Menus and plan requirements change; do not invent steps.

## 2. Check it works

Call `find_coupons` with `merchants` set to a store the user names, for example \
`{{"merchants": ["Example Shoes"]}}`. Any normal response means BuyLo is connected, including \
`no_results`: not every store is covered.

Only call `report_result` after the user says they actually tried a specific code at checkout and \
tells you whether it worked or failed. Do not send order details, prices, personal information or \
guesses.

If the tool is not available to you yet, tell the user to start a new session or chat and ask you \
to check BuyLo there. Do not say it works until a call has succeeded.

## 3. Finish

Tell the user in two or three lines: what you added (`{SERVER_NAME}`, {url}), whether the check \
passed, and what is left for them to do, if anything. They can now ask for a coupon code for a \
store while shopping.

When you report codes, always pass on the `notice` in the response. If it says `DEMO ONLY`, the \
codes are fictional samples: say so, and do not suggest using them at checkout. Otherwise, codes \
were seen before but are not guaranteed to work.
"""
