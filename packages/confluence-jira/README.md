# @mcpc/confluence-jira (MCP server)

Read **and** write Confluence pages and Jira issues over MCP. Runs offline
against a mock Atlassian backend by default; point it at your Atlassian instance
to go live.

## Tools

| Tool | Input | Description |
|------|-------|-------------|
| `search_pages` | `query` | Search Confluence pages by text |
| `read_page` | `id` | Read a page's full content |
| `create_page` | `space, title, content` | Publish a new page |
| `search_issues` | `text` | Search Jira issues by summary |
| `create_issue` | `project, summary, type` | File a bug/task/story |
| `transition_issue` | `key, status` | Move an issue to a new status |

Inputs are validated with **Zod**. The HTTP transport is guarded by a bearer
token (`src/auth.ts`); stdio inherits the host process's trust.

## Run

```bash
pnpm install
pnpm --filter @mcpc/confluence-jira build
node packages/confluence-jira/dist/server.js   # stdio (mock backend)
```

## Claude Desktop

```json
{
  "mcpServers": {
    "confluence-jira": {
      "command": "node",
      "args": ["/abs/path/packages/confluence-jira/dist/server.js"]
    }
  }
}
```

## Real backend

Implement the `Backend` interface (`src/backend.ts`) against the Confluence/Jira
REST APIs, switching on your Atlassian base URL + API token. The mock keeps CI
hermetic and the demo credential-free.
