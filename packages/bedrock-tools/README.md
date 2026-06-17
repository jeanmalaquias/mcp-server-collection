# bedrock-tools (MCP server)

Bridges MCP clients and agent frameworks to **AWS Bedrock**: model invocation,
Knowledge Base retrieval, and Bedrock Agent invocation. Runs offline against a
mock backend by default; install the `aws` extra and provide credentials to go
live.

## Tools

| Tool | Input | Description |
|------|-------|-------------|
| `invoke_claude` | `prompt: str, max_tokens: int = 1024` | Invoke a Claude model on Bedrock |
| `invoke_llama` | `prompt: str, max_tokens: int = 1024` | Invoke a Llama model on Bedrock |
| `knowledge_base_retrieve` | `kb_id: str, query: str, k: int = 5` | RAG retrieval from a Bedrock Knowledge Base |
| `agent_invoke` | `agent_id: str, text: str, session_id?: str` | Invoke a managed Bedrock Agent |

## Run

```bash
pip install -e .
python -m bedrock_mcp.server                  # stdio (mock backend)
MCP_TRANSPORT=http python -m bedrock_mcp.server   # Streamable HTTP / SSE
```

## Claude Desktop

```json
{
  "mcpServers": {
    "bedrock": {
      "command": "python",
      "args": ["-m", "bedrock_mcp.server"]
    }
  }
}
```

## Real backend

`pip install "bedrock-tools-mcp[aws]"`, configure AWS credentials/region, and
implement the `Backend` interface over `bedrock-runtime` /
`bedrock-agent-runtime`. The mock keeps CI hermetic and credential-free.
