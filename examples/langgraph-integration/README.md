# LangGraph integration

Loads tools from several servers in the collection (over stdio) and composes
them into a LangGraph ReAct agent via
[`langchain-mcp-adapters`](https://github.com/langchain-ai/langchain-mcp-adapters).

```bash
pip install langgraph langchain-mcp-adapters langchain-anthropic
pip install -e ../../packages/postgres-pgvector -e ../../packages/bedrock-tools
pnpm --filter @mcpc/confluence-jira build   # build the TS server first
export ANTHROPIC_API_KEY=...
python agent.py
```

The servers run on their mock backends, so the agent works end-to-end without
any backend credentials. See [agent.py](agent.py).
