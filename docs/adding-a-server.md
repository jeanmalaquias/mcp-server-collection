# Adding a server

Follow the conventions in [architecture.md](architecture.md). The shape is the
same in both languages.

## Python (FastMCP)

1. `packages/<name>/pyproject.toml` (depends on `mcp`, `pydantic`); console
   script `<name> = "<pkg>.server:main"`.
2. `backend.py` — a `Backend` Protocol + a deterministic `MockBackend` + Pydantic
   models for inputs/outputs. All tool logic lives here.
3. `server.py` — `build_server(backend)` registers `@mcp.tool()` functions with
   typed signatures + prescriptive docstrings; `main()` runs stdio or
   `streamable-http` via `MCP_TRANSPORT`.
4. `tests/` — test the mock backend and assert `build_server().list_tools()`;
   call tools via `server.call_tool(...)` for full coverage.
5. `README.md` with a Claude Desktop snippet. Add the package to the
   `publish-pypi.yml` and `test.yml` matrices.

## TypeScript (`@modelcontextprotocol/sdk`)

1. `packages/<name>/package.json` (`@modelcontextprotocol/sdk`, `zod`); `bin`
   pointing at `dist/server.js`. Add the package to `pnpm-workspace.yaml`.
2. `backend.ts` — a `Backend` interface + `MockBackend` + result types.
3. `tools.ts` — `makeTools(backend)` returns tool defs with **Zod** schemas and
   prescriptive descriptions.
4. `auth.ts` — bearer-token check for the HTTP transport.
5. `server.ts` — `buildServer(backend)` registers the tools; `main()` connects a
   `StdioServerTransport`.
6. `test/` — vitest over the tool handlers + auth.

Validate any server with the [MCP Inspector](https://github.com/modelcontextprotocol/inspector):
`npx @modelcontextprotocol/inspector <command>`.
