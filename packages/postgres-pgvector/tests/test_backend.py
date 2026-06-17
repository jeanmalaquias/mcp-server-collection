import asyncio

from pgvector_mcp.backend import Document, MockBackend, get_backend
from pgvector_mcp.server import build_server


def test_semantic_search_ranks_by_overlap():
    b = MockBackend()
    hits = b.semantic_search("vector similarity search", k=5)
    assert hits
    assert hits[0].id == "doc-1"  # best token overlap
    assert hits == sorted(hits, key=lambda h: h.score, reverse=True)


def test_semantic_search_respects_k():
    b = MockBackend()
    assert len(b.semantic_search("pgvector index search", k=1)) == 1
    assert b.semantic_search("anything", k=0) == []


def test_sql_query_count_and_rows():
    b = MockBackend()
    assert b.sql_query("SELECT count(*) FROM documents") == [{"count": 3}]
    rows = b.sql_query("SELECT * FROM documents")
    assert len(rows) == 3
    assert {"id", "text", "metadata"} <= set(rows[0])


def test_vector_upsert_creates_then_updates():
    b = MockBackend()
    created = b.vector_upsert(Document(id="x", text="new doc about search"))
    assert created["status"] == "created"
    updated = b.vector_upsert(Document(id="x", text="changed"))
    assert updated["status"] == "updated"
    assert b.semantic_search("changed", k=5)[0].id == "x"


def test_semantic_search_skips_empty_token_docs():
    b = MockBackend(seed=[Document(id="empty", text="!!!"),
                          Document(id="real", text="vector search")])
    assert [h.id for h in b.semantic_search("vector", k=5)] == ["real"]


def test_get_backend_returns_mock():
    assert isinstance(get_backend(), MockBackend)


def test_build_server_registers_three_tools():
    server = build_server(MockBackend())
    tools = asyncio.run(server.list_tools())
    assert {t.name for t in tools} == {"semantic_search", "sql_query", "vector_upsert"}


def test_tools_are_callable_through_the_server():
    server = build_server(MockBackend())

    async def _calls():
        await server.call_tool("semantic_search", {"query": "vector", "k": 2})
        await server.call_tool("sql_query", {"sql": "SELECT count(*) FROM documents"})
        await server.call_tool(
            "vector_upsert", {"id": "z", "text": "indexed via tool"}
        )

    asyncio.run(_calls())
