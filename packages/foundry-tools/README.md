# foundry-tools (MCP server)

Bridges MCP clients and agent frameworks to **Azure AI Foundry**: model chat,
Azure AI Search, and the Agent Service. Runs offline against a mock backend by
default; install the `azure` extra and provide credentials to go live.

## Tools

| Tool | Input | Description |
|------|-------|-------------|
| `foundry_chat` | `prompt: str, max_tokens: int = 1024` | Chat with a Foundry (Azure OpenAI) model |
| `foundry_search` | `index: str, query: str, k: int = 5` | Query an Azure AI Search index (RAG) |
| `foundry_agent_run` | `agent_id: str, text: str, thread_id?: str` | Run an Azure AI Agent Service agent |

## Run

```bash
pip install -e .
python -m foundry_mcp.server                  # stdio (mock backend)
MCP_TRANSPORT=http python -m foundry_mcp.server   # Streamable HTTP / SSE
```

## Claude Desktop

```json
{
  "mcpServers": {
    "foundry": {
      "command": "python",
      "args": ["-m", "foundry_mcp.server"]
    }
  }
}
```

## Real backend

`pip install "foundry-tools-mcp[azure]"`, configure your Azure OpenAI endpoint /
key and Azure AI Search, and implement the `Backend` interface. The mock keeps
CI hermetic and credential-free.
