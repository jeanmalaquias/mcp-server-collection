# MCP Server Collection

> Five **production-grade** [Model Context Protocol](https://modelcontextprotocol.io)
> servers — TypeScript and Python — with typed tool schemas (Zod / Pydantic),
> stdio **and** HTTP transports, mock-by-default backends (so they run offline),
> tests, and an npm / PyPI publish pipeline.

<!-- Badges placeholder: test, publish-npm, publish-pypi, license -->

---

## The servers

| Package | Lang | Tools | Backend |
|---------|------|-------|---------|
| [`confluence-jira`](packages/confluence-jira) | TS | `search_pages` `read_page` `create_page` `search_issues` `create_issue` `transition_issue` | Atlassian REST (mock default) |
| [`postgres-pgvector`](packages/postgres-pgvector) | Py | `semantic_search` `sql_query` `vector_upsert` | Postgres + pgvector (mock default) |
| [`hotel-crm`](packages/hotel-crm) | TS | `search_reservations` `get_guest_profile` `list_loyalty_rewards` | Mock CRM (portable) |
| [`bedrock-tools`](packages/bedrock-tools) | Py | `invoke_claude` `invoke_llama` `knowledge_base_retrieve` `agent_invoke` | AWS Bedrock (mock default) |
| [`foundry-tools`](packages/foundry-tools) | Py | `foundry_chat` `foundry_search` `foundry_agent_run` | Azure AI Foundry (mock default) |

Every server **runs with zero credentials** out of the box (mock backend), so you
can try it, test it, and demo it before wiring a real backend.

## Why it's production-grade

- **Typed schemas** on every tool — Zod (TS) / Pydantic (Py); no untyped inputs.
- **Two transports** — `stdio` (Claude Desktop, local agents) and **HTTP**
  (Streamable HTTP / SSE) with bearer-token auth for remote use.
- **Backend-behind-an-interface** — mock by default, real backend by config.
- **Tested** — unit tests against the mock backend; MCP Inspector–validatable.
- **Composable** — `examples/` wires the servers into LangGraph and Semantic
  Kernel agents.
- **Publishable** — Changesets → npm, Trusted Publishing → PyPI.

See [docs/architecture.md](docs/architecture.md) for the full design and the
conventions every server follows.

## Quick start

### A Python server (stdio)

```bash
cd packages/postgres-pgvector
pip install -e .
python -m pgvector_mcp.server            # speaks MCP over stdio (mock backend)
```

### A TypeScript server (stdio)

```bash
pnpm install
pnpm --filter @mcpc/confluence-jira build
node packages/confluence-jira/dist/server.js
```

### Claude Desktop

Drop a server into `claude_desktop_config.json` — see
[examples/claude-desktop-config](examples/claude-desktop-config).

## Status

- [x] `confluence-jira` (TS) — 8 tests, tsc clean
- [x] `hotel-crm` (TS) — 5 tests, tsc clean
- [x] `postgres-pgvector` (Py) — 8 tests, 100% coverage
- [x] `bedrock-tools` (Py) — 6 tests, 100% coverage
- [x] `foundry-tools` (Py) — 6 tests, 100% coverage
- [x] LangGraph + Semantic Kernel + Claude Desktop integration examples
- [x] CI (`test.yml`) + npm/PyPI publish workflows

All five servers build and pass their tests; every server runs on a mock backend
with zero credentials.

## License

MIT (see [LICENSE](LICENSE)).
