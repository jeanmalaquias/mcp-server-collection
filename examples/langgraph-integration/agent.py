"""Compose the MCP servers into a LangGraph ReAct agent.

Uses `langchain-mcp-adapters` to load tools from multiple MCP servers over stdio
and hand them to a LangGraph agent. Illustrative — install the deps and provide
a model key to run:

    pip install langgraph langchain-mcp-adapters langchain-anthropic
    python agent.py
"""

from __future__ import annotations

import asyncio


async def main() -> None:
    from langchain_mcp_adapters.client import MultiServerMCPClient
    from langgraph.prebuilt import create_react_agent

    # Each entry launches a server over stdio (mock backends — no credentials).
    client = MultiServerMCPClient(
        {
            "pgvector": {
                "command": "python",
                "args": ["-m", "pgvector_mcp.server"],
                "transport": "stdio",
            },
            "bedrock": {
                "command": "python",
                "args": ["-m", "bedrock_mcp.server"],
                "transport": "stdio",
            },
            "confluence-jira": {
                "command": "node",
                "args": ["../../packages/confluence-jira/dist/server.js"],
                "transport": "stdio",
            },
        }
    )

    tools = await client.get_tools()
    agent = create_react_agent("anthropic:claude-opus-4-8", tools)

    result = await agent.ainvoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Search our docs for the release process, then "
                    "file a Jira bug summarizing any gap you find.",
                }
            ]
        }
    )
    print(result["messages"][-1].content)


if __name__ == "__main__":
    asyncio.run(main())
