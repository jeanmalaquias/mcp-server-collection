"""bedrock-tools MCP server (FastMCP).

Exposes AWS Bedrock model invocation, knowledge-base retrieval, and agent
invocation as MCP tools — a bridge between MCP clients/agent frameworks and
Bedrock. Runs offline against a mock backend by default.

    python -m bedrock_mcp.server                  # stdio
    MCP_TRANSPORT=http python -m bedrock_mcp.server   # Streamable HTTP / SSE
"""

from __future__ import annotations

import os

from .backend import (
    CLAUDE_MODEL,
    LLAMA_MODEL,
    AgentResult,
    Backend,
    Completion,
    Passage,
    get_backend,
)


def build_server(backend: Backend | None = None):
    """Construct a FastMCP server with the four Bedrock tools registered."""
    from mcp.server.fastmcp import FastMCP

    backend = backend or get_backend()
    mcp = FastMCP("bedrock-tools")

    @mcp.tool()
    def invoke_claude(prompt: str, max_tokens: int = 1024) -> Completion:
        """Invoke a Claude model on Bedrock. Use for general reasoning/generation."""
        return backend.invoke(CLAUDE_MODEL, prompt, max_tokens)

    @mcp.tool()
    def invoke_llama(prompt: str, max_tokens: int = 1024) -> Completion:
        """Invoke a Llama model on Bedrock. Use for open-weights generation."""
        return backend.invoke(LLAMA_MODEL, prompt, max_tokens)

    @mcp.tool()
    def knowledge_base_retrieve(kb_id: str, query: str, k: int = 5) -> list[Passage]:
        """Retrieve passages from a Bedrock Knowledge Base. Use for RAG grounding."""
        return backend.knowledge_base_retrieve(kb_id, query, k)

    @mcp.tool()
    def agent_invoke(agent_id: str, text: str, session_id: str = "") -> AgentResult:
        """Invoke a Bedrock Agent. Use when a managed multi-step agent should run."""
        return backend.agent_invoke(agent_id, text, session_id)

    return mcp


def main() -> None:  # pragma: no cover - process entry point
    transport = "streamable-http" if os.getenv("MCP_TRANSPORT") == "http" else "stdio"
    build_server().run(transport=transport)


if __name__ == "__main__":  # pragma: no cover
    main()
