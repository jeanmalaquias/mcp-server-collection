import asyncio

from foundry_mcp.backend import DEFAULT_MODEL, MockBackend, get_backend
from foundry_mcp.server import build_server


def test_chat_returns_completion_with_usage():
    c = MockBackend().chat("hello there", 1024)
    assert c.model == DEFAULT_MODEL
    assert c.prompt_tokens == 2
    assert c.completion_tokens > 0


def test_chat_truncates_to_max_tokens():
    assert len(MockBackend().chat("x" * 400, max_tokens=1).text) <= 4


def test_search_returns_k_ranked():
    hits = MockBackend().search("idx", "vector search", k=3)
    assert len(hits) == 3
    assert hits == sorted(hits, key=lambda h: h.score, reverse=True)
    assert MockBackend().search("idx", "q", k=0) == []


def test_agent_run_defaults_thread():
    b = MockBackend()
    assert b.agent_run("a", "t", "").thread_id == "mock-thread"
    assert b.agent_run("a", "t", "th-1").thread_id == "th-1"


def test_get_backend_returns_mock():
    assert isinstance(get_backend(), MockBackend)


def test_build_server_registers_three_tools_and_calls_them():
    server = build_server(MockBackend())
    tools = asyncio.run(server.list_tools())
    assert {t.name for t in tools} == {
        "foundry_chat", "foundry_search", "foundry_agent_run"
    }

    async def _calls():
        await server.call_tool("foundry_chat", {"prompt": "hi"})
        await server.call_tool("foundry_search", {"index": "i", "query": "q"})
        await server.call_tool("foundry_agent_run", {"agent_id": "a", "text": "t"})

    asyncio.run(_calls())
