"""foundry-tools MCP server (FastMCP).

Exposes Azure AI Foundry chat, search, and agent-run as MCP tools. Runs offline
against a mock backend by default.

    python -m foundry_mcp.server                  # stdio
    MCP_TRANSPORT=http python -m foundry_mcp.server   # Streamable HTTP / SSE
"""

from __future__ import annotations

import os

from .backend import AgentResult, Backend, Completion, SearchHit, get_backend


def build_server(backend: Backend | None = None):
    """Construct a FastMCP server with the three Foundry tools registered."""
    from mcp.server.fastmcp import FastMCP

    backend = backend or get_backend()
    mcp = FastMCP("foundry-tools")

    @mcp.tool()
    def foundry_chat(prompt: str, max_tokens: int = 1024) -> Completion:
        """Chat with an Azure AI Foundry model. Use for reasoning/generation."""
        return backend.chat(prompt, max_tokens)

    @mcp.tool()
    def foundry_search(index: str, query: str, k: int = 5) -> list[SearchHit]:
        """Query an Azure AI Search index. Use for RAG grounding over Foundry data."""
        return backend.search(index, query, k)

    @mcp.tool()
    def foundry_agent_run(agent_id: str, text: str, thread_id: str = "") -> AgentResult:
        """Run an Azure AI Agent Service agent. Use for managed multi-step agents."""
        return backend.agent_run(agent_id, text, thread_id)

    return mcp


def main() -> None:  # pragma: no cover - process entry point
    transport = "streamable-http" if os.getenv("MCP_TRANSPORT") == "http" else "stdio"
    build_server().run(transport=transport)


if __name__ == "__main__":  # pragma: no cover
    main()
