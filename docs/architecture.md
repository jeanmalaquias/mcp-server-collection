# MCP Server Collection — Architecture

> Status: **Design** · Owner: Jean Malaquias · Last updated: 2026-06-16

A monorepo of five production-grade [Model Context Protocol](https://modelcontextprotocol.io)
servers spanning TypeScript and Python. This document is the authoritative design
and the conventions every server follows.

---

## 1. Why a collection (and why these five)

MCP is the emerging standard for exposing tools, data, and prompts to LLM
applications in a portable way: write a server once, and it works with Claude
Desktop, an agent framework, or any MCP-aware client. Most public examples are
toy single-tool servers. This collection demonstrates the production surface —
typed schemas, two transports, auth, tests, and a publish pipeline — across five
servers chosen to cover the real integration surface area:

| Package | Lang | Tools | Why it's here |
|---------|------|-------|---------------|
| `confluence-jira` | TS | search_pages, read_page, create_page, search_issues, create_issue, transition_issue | Almost every enterprise runs Atlassian; read **and** write |
| `postgres-pgvector` | Py | semantic_search, sql_query, vector_upsert | Hybrid semantic + structured retrieval — the RAG backbone |
| `hotel-crm` | TS | search_reservations, get_guest_profile, list_loyalty_rewards | Domain server over a mock backend; portable, no real data |
| `bedrock-tools` | Py | invoke_claude, invoke_llama, knowledge_base_retrieve, agent_invoke | Bridge agent frameworks ↔ AWS Bedrock |
| `foundry-tools` | Py | foundry_chat, foundry_search, foundry_agent_run | Same for Azure AI Foundry (Microsoft signal) |

---

## 2. Monorepo layout

```
mcp-server-collection/
├── pnpm-workspace.yaml          # TS workspace (packages/*)
├── package.json                 # root scripts (build/test/lint across TS pkgs)
├── packages/
│   ├── confluence-jira/         # TS: @modelcontextprotocol/sdk + Zod
│   ├── hotel-crm/               # TS
│   ├── postgres-pgvector/       # Py: mcp (FastMCP) + Pydantic
│   ├── bedrock-tools/           # Py
│   └── foundry-tools/           # Py
├── examples/
│   ├── claude-desktop-config/   # drop-in config snippets
│   ├── langgraph-integration/   # compose servers in a LangGraph agent
│   └── semantic-kernel/         # the same, in Semantic Kernel
├── docs/
└── .github/workflows/           # test, publish-npm, publish-pypi
```

TypeScript packages share the pnpm workspace; Python packages are independent
(each its own `pyproject.toml`, installable from PyPI). They co-locate here for
one discoverable collection and shared CI.

---

## 3. Conventions every server follows

These are the non-negotiables that make a server "production-grade" rather than a
demo:

1. **Typed tool schemas.** Every tool declares its input with **Zod** (TS) or a
   **Pydantic-typed signature** (Py). No untyped `any`/`dict` tool inputs. The
   schema is what the model sees and what the SDK validates.
2. **Prescriptive descriptions.** Each tool's description states *when* to call
   it, not just what it does — this measurably improves tool selection.
3. **Backend behind an interface, mock by default.** Tool logic never calls a
   live API directly. It calls a `Backend` interface whose default is an
   in-memory mock, so every server **runs offline, is unit-testable, and is safe
   to demo**. A real backend (Atlassian REST, asyncpg, boto3, Azure SDK) is
   swapped in by config/env.
4. **Two transports.** `stdio` (the default, for Claude Desktop and local
   clients) and **HTTP** (Streamable HTTP / SSE, for remote/multi-tenant use).
5. **Auth on HTTP.** The HTTP transport sits behind a bearer-token / OAuth2
   check; stdio inherits the host process's trust boundary.
6. **Tests + Inspector.** Unit tests cover the tool logic; each server is also
   validatable with the [MCP Inspector](https://github.com/modelcontextprotocol/inspector).
7. **A README with a copy-paste Claude Desktop snippet.**

### The backend pattern (illustrative)

```python
# Python — FastMCP tool delegates to an injectable backend
@mcp.tool()
def get_guest_profile(guest_id: str) -> GuestProfile:
    """Fetch a guest's CRM profile. Call when you need loyalty tier or stay history."""
    return backend.get_guest(guest_id)   # backend default = MockBackend()
```

```ts
// TypeScript — Zod-typed tool delegates to an injectable backend
server.tool(
  "get_guest_profile",
  { guestId: z.string().describe("CRM guest id") },
  async ({ guestId }) => textResult(await backend.getGuest(guestId)),
);
```

---

## 4. Transports & auth

- **stdio** — the process speaks MCP over stdin/stdout. Trust = whoever launched
  it (Claude Desktop, a local agent). No network auth needed.
- **HTTP (Streamable HTTP / SSE)** — for remote or multi-tenant deployment. A
  bearer token (JWT/OAuth2 access token) is validated before any tool runs;
  unauthenticated requests get 401. Per-tenant credentials for the *downstream*
  backend (Atlassian token, AWS role, DB DSN) are resolved per request, never
  baked into the server image.

---

## 5. Testing strategy

| Layer | How |
|-------|-----|
| Tool logic | Unit tests against the mock backend (Python: pytest; TS: vitest) — fast, hermetic, the coverage target |
| Schema | Construct each tool's input model / Zod schema and assert validation |
| Protocol | MCP Inspector validates the server speaks MCP correctly (manual / CI smoke) |
| Integration | The `examples/` compose real servers into a LangGraph and a Semantic Kernel agent |

The backend-mock pattern is what makes the tool logic testable without network or
credentials — CI runs green with zero secrets.

---

## 6. Publishing

- **TS** → npm, versioned with [Changesets](https://github.com/changesets/changesets);
  `publish-npm.yml` publishes on a tagged release.
- **Python** → PyPI; `publish-pypi.yml` builds the wheel/sdist and publishes on a
  tag, using PyPI Trusted Publishing (OIDC, no long-lived token).
- Semantic versioning across the board; each package versions independently.

---

## 7. Adding a server

See [adding-a-server.md](adding-a-server.md). In short: scaffold the package,
define the `Backend` interface + a mock, declare tools with typed schemas and
prescriptive descriptions, wire stdio + HTTP, add tests and a README with a
Claude Desktop snippet, and register it in CI.
