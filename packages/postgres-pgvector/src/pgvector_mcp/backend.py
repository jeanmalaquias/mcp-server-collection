"""Backend for the postgres-pgvector MCP server.

Tool logic talks to this ``Backend`` interface, never to a database directly.
The default ``MockBackend`` is in-memory and deterministic, so the server runs
offline and is fully unit-testable. A real implementation backed by asyncpg +
pgvector slots in behind the same interface (see ``PgVectorBackend`` stub).
"""

from __future__ import annotations

import re
from typing import Protocol, runtime_checkable

from pydantic import BaseModel, Field

_WORD = re.compile(r"[a-z0-9]+")


def _tokens(text: str) -> set[str]:
    return set(_WORD.findall(text.lower()))


class Document(BaseModel):
    """A stored document with optional metadata."""

    id: str
    text: str
    metadata: dict[str, str] = Field(default_factory=dict)


class SearchHit(BaseModel):
    """A semantic-search result."""

    id: str
    text: str
    score: float
    metadata: dict[str, str] = Field(default_factory=dict)


@runtime_checkable
class Backend(Protocol):
    """Storage + retrieval operations the tools depend on."""

    def semantic_search(self, query: str, k: int) -> list[SearchHit]: ...
    def sql_query(self, sql: str) -> list[dict]: ...
    def vector_upsert(self, document: Document) -> dict: ...


class MockBackend:
    """Deterministic in-memory backend (token-overlap similarity)."""

    def __init__(self, seed: list[Document] | None = None) -> None:
        self._docs: dict[str, Document] = {}
        for doc in seed or _DEFAULT_SEED:
            self._docs[doc.id] = doc

    def semantic_search(self, query: str, k: int) -> list[SearchHit]:
        q = _tokens(query)
        hits: list[SearchHit] = []
        for doc in self._docs.values():
            d = _tokens(doc.text)
            if not d:
                continue
            overlap = len(q & d)
            score = overlap / len(q | d) if (q | d) else 0.0
            if overlap:
                hits.append(
                    SearchHit(id=doc.id, text=doc.text, score=round(score, 4),
                              metadata=doc.metadata)
                )
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[: max(0, k)]

    def sql_query(self, sql: str) -> list[dict]:
        lowered = sql.lower()
        if "count" in lowered:
            return [{"count": len(self._docs)}]
        return [doc.model_dump() for doc in self._docs.values()]

    def vector_upsert(self, document: Document) -> dict:
        created = document.id not in self._docs
        self._docs[document.id] = document
        return {"id": document.id, "status": "created" if created else "updated"}


_DEFAULT_SEED = [
    Document(id="doc-1", text="pgvector adds vector similarity search to Postgres.",
             metadata={"source": "seed"}),
    Document(id="doc-2", text="Hybrid search combines BM25 keyword and dense vectors.",
             metadata={"source": "seed"}),
    Document(id="doc-3", text="HNSW and IVFFlat are pgvector index types.",
             metadata={"source": "seed"}),
]


def get_backend() -> Backend:
    """Return the configured backend (mock by default)."""
    # A real deployment switches on env (e.g. DATABASE_URL) to PgVectorBackend.
    return MockBackend()
