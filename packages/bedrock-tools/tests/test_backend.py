import asyncio

from bedrock_mcp.backend import CLAUDE_MODEL, LLAMA_MODEL, MockBackend, get_backend
from bedrock_mcp.server import build_server


def test_invoke_returns_completion_with_usage():
    b = MockBackend()
    c = b.invoke(CLAUDE_MODEL, "hello world", 1024)
    assert c.model == CLAUDE_MODEL
    assert c.text
    assert c.input_tokens == 2
    assert c.output_tokens > 0


def test_invoke_truncates_to_max_tokens():
    b = MockBackend()
    short = b.invoke(LLAMA_MODEL, "x" * 500, max_tokens=1)
    assert len(short.text) <= 4


def test_knowledge_base_retrieve_returns_k_ranked():
    b = MockBackend()
    hits = b.knowledge_base_retrieve("kb-1", "vector search", k=3)
    assert len(hits) == 3
    assert hits == sorted(hits, key=lambda p: p.score, reverse=True)
    assert b.knowledge_base_retrieve("kb-1", "q", k=0) == []


def test_agent_invoke_defaults_session():
    b = MockBackend()
    assert b.agent_invoke("agent-1", "do it", "").session_id == "mock-session"
    assert b.agent_invoke("agent-1", "do it", "s-9").session_id == "s-9"


def test_get_backend_returns_mock():
    assert isinstance(get_backend(), MockBackend)


def test_build_server_registers_four_tools_and_calls_them():
    server = build_server(MockBackend())
    tools = asyncio.run(server.list_tools())
    assert {t.name for t in tools} == {
        "invoke_claude", "invoke_llama", "knowledge_base_retrieve", "agent_invoke"
    }

    async def _calls():
        await server.call_tool("invoke_claude", {"prompt": "hi"})
        await server.call_tool("invoke_llama", {"prompt": "hi"})
        await server.call_tool("knowledge_base_retrieve", {"kb_id": "k", "query": "q"})
        await server.call_tool("agent_invoke", {"agent_id": "a", "text": "t"})

    asyncio.run(_calls())
