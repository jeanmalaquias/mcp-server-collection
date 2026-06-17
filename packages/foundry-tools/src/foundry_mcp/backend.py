"""Backend for the foundry-tools MCP server.

Tools call this ``Backend`` interface, not the Azure SDKs directly. The default
``MockBackend`` is deterministic and offline; a real implementation wraps Azure
AI Foundry (Azure OpenAI chat, Azure AI Search, the Agent Service) behind the
same interface.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel


class Completion(BaseModel):
    """A chat completion."""

    text: str
    model: str
    prompt_tokens: int = 0
    completion_tokens: int = 0


class SearchHit(BaseModel):
    """An Azure AI Search result."""

    content: str
    score: float
    source: str = ""


class AgentResult(BaseModel):
    """An Azure AI Agent Service run result."""

    output: str
    thread_id: str


@runtime_checkable
class Backend(Protocol):
    def chat(self, prompt: str, max_tokens: int) -> Completion: ...
    def search(self, index: str, query: str, k: int) -> list[SearchHit]: ...
    def agent_run(self, agent_id: str, text: str, thread_id: str) -> AgentResult: ...


DEFAULT_MODEL = "gpt-4o"


class MockBackend:
    """Deterministic, offline stand-in for Azure AI Foundry services."""

    def chat(self, prompt: str, max_tokens: int) -> Completion:
        text = f"[{DEFAULT_MODEL}] response to: {prompt[:80]}"
        return Completion(
            text=text[: max_tokens * 4] if max_tokens else text,
            model=DEFAULT_MODEL,
            prompt_tokens=len(prompt.split()),
            completion_tokens=len(text.split()),
        )

    def search(self, index: str, query: str, k: int) -> list[SearchHit]:
        return [
            SearchHit(
                content=f"[{index}] hit {i + 1} for '{query[:40]}'.",
                score=round(1.0 - i * 0.1, 2),
                source=f"{index}/doc-{i + 1}",
            )
            for i in range(max(0, k))
        ]

    def agent_run(self, agent_id: str, text: str, thread_id: str) -> AgentResult:
        return AgentResult(
            output=f"[foundry agent {agent_id}] handled: {text[:80]}",
            thread_id=thread_id or "mock-thread",
        )


def get_backend() -> Backend:
    """Return the configured backend (mock by default)."""
    return MockBackend()
