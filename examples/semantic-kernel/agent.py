"""Compose the MCP servers into a Semantic Kernel agent.

Semantic Kernel loads MCP servers as plugins via `MCPStdioPlugin`. Illustrative —
install the deps and provide a model key to run:

    pip install semantic-kernel
    python agent.py
"""

from __future__ import annotations

import asyncio


async def main() -> None:
    from semantic_kernel import Kernel
    from semantic_kernel.connectors.ai.open_ai import AzureChatCompletion
    from semantic_kernel.connectors.mcp import MCPStdioPlugin

    kernel = Kernel()
    kernel.add_service(AzureChatCompletion(service_id="chat"))

    # Each MCP server becomes a Semantic Kernel plugin (mock backends).
    async with (
        MCPStdioPlugin(
            name="pgvector", command="python", args=["-m", "pgvector_mcp.server"]
        ) as pgvector,
        MCPStdioPlugin(
            name="foundry", command="python", args=["-m", "foundry_mcp.server"]
        ) as foundry,
    ):
        kernel.add_plugin(pgvector)
        kernel.add_plugin(foundry)

        # The kernel's planner/agent can now call semantic_search, foundry_chat, etc.
        functions = [f.fully_qualified_name for f in kernel.get_full_list_of_function_metadata()]
        print("Available MCP tools:", functions)


if __name__ == "__main__":
    asyncio.run(main())
