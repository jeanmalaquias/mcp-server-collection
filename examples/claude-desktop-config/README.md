# Claude Desktop config

Add any subset of these servers to your `claude_desktop_config.json`
(macOS: `~/Library/Application Support/Claude/`, Windows:
`%APPDATA%\Claude\`), then restart Claude Desktop.

- **TypeScript servers** (`confluence-jira`, `hotel-crm`): build first with
  `pnpm -r build`, then point `args` at the absolute path of the package's
  `dist/server.js`.
- **Python servers** (`pgvector`, `bedrock`, `foundry`): `pip install -e` each
  package (or `pip install` from PyPI), then run as a module as shown.

All servers run on their **mock backends** with zero credentials, so they work
in Claude Desktop immediately. See [the combined config](claude_desktop_config.json).
