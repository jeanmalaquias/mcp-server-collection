# Semantic Kernel integration

Loads servers from the collection as Semantic Kernel plugins via
`MCPStdioPlugin`, mirroring the LangGraph example for the Microsoft stack.

```bash
pip install semantic-kernel
pip install -e ../../packages/postgres-pgvector -e ../../packages/foundry-tools
# configure your Azure OpenAI chat service for the kernel
python agent.py
```

Each MCP server becomes a plugin whose tools the kernel's agent/planner can
call. See [agent.py](agent.py).
