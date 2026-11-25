"""The AI gateway protocol (architecture.md, Section 5).

This file imports only the Python standard library, because `agent_core.py` depends on it and both
are copied into the exported `run_agent.py` (architecture.md, Section 5.2).
"""

from dataclasses import dataclass
from typing import Any, Literal, Protocol

MessageRole = Literal["system", "user", "assistant"]
ResponseFormat = Literal["text", "json"]

EMBEDDING_DIMENSIONS = 384

# Every prompt starts its first system message with `task_header(<task>)`. The live model ignores
# it; the fake model uses it to choose its fixed answer.
AiTask = Literal["follow-up-questions", "brief", "skill-routing", "agent-answer"]

# Conventions shared by agent_core.py and the fake model:
# knowledge chunks are written as lines "[K1] text", and the result of an API action is sent back
# as a user message starting with ACTION_RESULT_PREFIX.
ACTION_RESULT_PREFIX = "ACTION_RESULT"


def task_header(task: AiTask) -> str:
    return f"[agentforge-task:{task}]"


@dataclass(frozen=True)
class ChatMessage:
    role: MessageRole
    content: str


@dataclass(frozen=True)
class ChatResult:
    content: str
    data: dict[str, Any] | None = None  # the parsed JSON object when response_format is "json"
    # Tokens used by the call (with its JSON repair, if any); None when the provider reports none.
    prompt_tokens: int | None = None
    completion_tokens: int | None = None


@dataclass(frozen=True)
class ProviderCredentials:
    """An OpenAI-compatible provider chosen by a builder for the agent preview (ADR-011)."""

    base_url: str
    api_key: str
    model: str

    def __repr__(self) -> str:
        return f"ProviderCredentials(base_url={self.base_url!r}, model={self.model!r})"


class ChatModel(Protocol):
    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult: ...


class Embedder(Protocol):
    def embed(self, texts: list[str]) -> list[list[float]]: ...
