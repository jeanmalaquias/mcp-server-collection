"""postgres-pgvector MCP server (FastMCP).

Exposes hybrid semantic + structured retrieval over the ``Backend`` interface.
Run over stdio (default) or Streamable HTTP:

    python -m pgvector_mcp.server                 # stdio
    MCP_TRANSPORT=http python -m pgvector_mcp.server   # HTTP/SSE

The ``mcp`` SDK is imported lazily so the package imports without it; install the
package to run the server. Tool logic lives in ``backend.py`` and is unit-tested
there.
"""

from __future__ import annotations

import os

from .backend import Backend, Document, SearchHit, get_backend


def build_server(backend: Backend | None = None):
    """Construct a FastMCP server with the three tools registered."""
    from mcp.server.fastmcp import FastMCP

    backend = backend or get_backend()
    mcp = FastMCP("postgres-pgvector")

    @mcp.tool()
    def semantic_search(query: str, k: int = 5) -> list[SearchHit]:
        """Find the most semantically similar stored passages.

        Call when the user asks a question that should be answered from indexed
        documents (RAG retrieval), not from structured columns.
        """
        return backend.semantic_search(query, k)

    @mcp.tool()
    def sql_query(sql: str) -> list[dict]:
        """Run a read-only structured query against the documents table.

        Call for counts, filters, or exact lookups where SQL is the right tool.
        """
        return backend.sql_query(sql)

    @mcp.tool()
    def vector_upsert(
        id: str, text: str, metadata: dict[str, str] | None = None
    ) -> dict:
        """Insert or update a document (and its embedding) in the store.

        Call to index new content so future semantic_search calls can find it.
        """
        return backend.vector_upsert(
            Document(id=id, text=text, metadata=metadata or {})
        )

    return mcp


def main() -> None:  # pragma: no cover - process entry point
    transport = "streamable-http" if os.getenv("MCP_TRANSPORT") == "http" else "stdio"
    build_server().run(transport=transport)


if __name__ == "__main__":  # pragma: no cover
    main()
