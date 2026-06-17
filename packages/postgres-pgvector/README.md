# postgres-pgvector (MCP server)

Hybrid **semantic + structured** retrieval over Postgres/pgvector, exposed as MCP
tools. Runs offline against an in-memory mock backend by default; point it at a
real database to go live.

## Tools

| Tool | Input | Description |
|------|-------|-------------|
| `semantic_search` | `query: str, k: int = 5` | Most semantically similar stored passages (RAG retrieval) |
| `sql_query` | `sql: str` | Read-only structured query (counts, filters, exact lookups) |
| `vector_upsert` | `id: str, text: str, metadata?: dict` | Index/replace a document and its embedding |

## Run

```bash
pip install -e .
python -m pgvector_mcp.server                  # stdio (mock backend)
MCP_TRANSPORT=http python -m pgvector_mcp.server   # Streamable HTTP / SSE
```

## Claude Desktop

```json
{
  "mcpServers": {
    "pgvector": {
      "command": "python",
      "args": ["-m", "pgvector_mcp.server"]
    }
  }
}
```

## Real backend

Install with `pip install "pgvector-mcp[postgres]"` and provide a `DATABASE_URL`;
implement `PgVectorBackend` against the same `Backend` interface (asyncpg +
pgvector). The mock keeps CI hermetic and the demo credential-free.
