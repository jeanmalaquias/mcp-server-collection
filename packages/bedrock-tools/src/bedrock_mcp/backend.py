"""Backend for the bedrock-tools MCP server.

Tools call this ``Backend`` interface, not boto3 directly. The default
``MockBackend`` is deterministic and offline so the server runs and tests
without AWS credentials; a real implementation wraps ``bedrock-runtime`` and
``bedrock-agent-runtime`` behind the same interface.
"""

from __future__ import annotations

from typing import Protocol, runtime_checkable

from pydantic import BaseModel


class Completion(BaseModel):
    """A model completion."""

    text: str
    model: str
    input_tokens: int = 0
    output_tokens: int = 0


class Passage(BaseModel):
    """A knowledge-base retrieval result."""

    content: str
    score: float
    source: str = ""


class AgentResult(BaseModel):
    """A Bedrock agent invocation result."""

    output: str
    session_id: str


@runtime_checkable
class Backend(Protocol):
    def invoke(self, model_id: str, prompt: str, max_tokens: int) -> Completion: ...
    def knowledge_base_retrieve(
        self, kb_id: str, query: str, k: int
    ) -> list[Passage]: ...
    def agent_invoke(
        self, agent_id: str, text: str, session_id: str
    ) -> AgentResult: ...


class MockBackend:
    """Deterministic, offline stand-in for Bedrock runtime + agent APIs."""

    def invoke(self, model_id: str, prompt: str, max_tokens: int) -> Completion:
        text = f"[{model_id}] response to: {prompt[:80]}"
        return Completion(
            text=text[: max_tokens * 4] if max_tokens else text,
            model=model_id,
            input_tokens=len(prompt.split()),
            output_tokens=len(text.split()),
        )

    def knowledge_base_retrieve(
        self, kb_id: str, query: str, k: int
    ) -> list[Passage]:
        return [
            Passage(
                content=f"KB {kb_id} passage {i + 1} relevant to '{query[:40]}'.",
                score=round(1.0 - i * 0.1, 2),
                source=f"{kb_id}#chunk-{i + 1}",
            )
            for i in range(max(0, k))
        ]

    def agent_invoke(self, agent_id: str, text: str, session_id: str) -> AgentResult:
        return AgentResult(
            output=f"[agent {agent_id}] handled: {text[:80]}",
            session_id=session_id or "mock-session",
        )


# Bedrock model ids (defaults; override per call).
CLAUDE_MODEL = "anthropic.claude-opus-4-8"
LLAMA_MODEL = "meta.llama3-3-70b-instruct-v1:0"


def get_backend() -> Backend:
    """Return the configured backend (mock by default)."""
    return MockBackend()
