export const MCP_SERVER_URL = 'https://mcp.getbuylo.com/mcp'

export type Platform = {
  id: string
  name: string
  note?: string
  steps: string[]
  command?: string
  docs?: { label: string; href: string }
}

export const PLATFORMS: Platform[] = [
  {
    id: 'claude',
    name: 'Claude',
    note: 'claude.ai and Claude Desktop',
    steps: [
      'Click your profile at the bottom left, then **Settings** → **Plugins**.',
      'Choose **Find and add more plugins** → **Add** → **Add custom connector**.',
      'Paste the server URL below and name it **buylo** on the next step.',
    ],
    command: MCP_SERVER_URL,
    docs: {
      label: 'Claude help: custom connectors',
      href: 'https://support.claude.com/en/articles/11175166-getting-started-with-custom-connectors-using-remote-mcp',
    },
  },
  {
    id: 'chatgpt',
    name: 'ChatGPT',
    note: 'chatgpt.com on desktop, not the mobile app',
    steps: [
      'Click your profile at the bottom left, then **Settings** → **Plugins** → **Browse Directory**.',
      'Choose **Add** → **Add Custom MCP Server** and name it **buylo**.',
      'Paste the server URL below, set authentication to none, tick **I understand and want to continue**, then **Create as a plugin**.',
      'In a new chat, type **@** and pick the plugin.',
    ],
    command: MCP_SERVER_URL,
    docs: {
      label: 'OpenAI help: MCP connectors in ChatGPT',
      href: 'https://help.openai.com/en/articles/12584461-developer-mode-apps-and-full-mcp-connectors-in-chatgpt-beta',
    },
  },
  {
    id: 'gemini',
    name: 'Gemini',
    note: 'gemini.google.com on desktop, not the mobile app',
    steps: [
      'Open the Gemini connectors page and click **+ Custom**.',
      'Paste the server URL below. Leave any client ID and secret empty, and name it **buylo** if asked.',
      'No **+ Custom** button? Work and school Google accounts may hide it. Try a personal account.',
    ],
    command: MCP_SERVER_URL,
    docs: { label: 'Open Gemini connectors', href: 'https://gemini.google.com/customize/connectors' },
  },
  {
    id: 'grok',
    name: 'Grok',
    note: 'grok.com',
    steps: [
      'Click your profile, then **Connect Apps**.',
      'Choose **Add a custom connector** at the bottom of the list and name it **buylo**.',
      'Paste the server URL below, leave **Headers** empty, and click **Add MCP**.',
    ],
    command: MCP_SERVER_URL,
  },
  {
    id: 'cursor',
    name: 'Cursor',
    steps: [
      'Open **~/.cursor/mcp.json**, creating it if needed.',
      'Add this entry under **mcpServers**, keeping any entries already there.',
      'Open Cursor’s MCP settings and check that **buylo** is turned on.',
    ],
    command: `"buylo": { "url": "${MCP_SERVER_URL}" }`,
    docs: { label: 'Cursor docs: MCP', href: 'https://cursor.com/docs/context/mcp' },
  },
  {
    id: 'claude-code',
    name: 'Claude Code',
    steps: ['Run this in your terminal, then start a new session.'],
    command: `claude mcp add --transport http --scope user buylo ${MCP_SERVER_URL}`,
    docs: { label: 'Claude Code docs: MCP', href: 'https://code.claude.com/docs/en/mcp' },
  },
  {
    id: 'codex',
    name: 'Codex',
    note: 'app, CLI and IDE extension share this setting',
    steps: ['Run this in your terminal, then start a new session.'],
    command: `codex mcp add buylo --url ${MCP_SERVER_URL}`,
    docs: { label: 'Codex docs: MCP', href: 'https://developers.openai.com/codex/mcp' },
  },
  {
    id: 'other',
    name: 'Something else',
    steps: [
      'Look for **custom connector** or **MCP server** in your app’s settings.',
      'Add a remote (streamable HTTP) server named **buylo** with the URL below.',
      'No sign-in, API key or headers needed.',
    ],
    command: MCP_SERVER_URL,
  },
]
