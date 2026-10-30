"""Agent logic shared by the platform and the exported runner (architecture.md, Section 5.1).

SKELETON - the function bodies are written by feature 006. This file may import only the Python
standard library and `protocol.py`, because both are copied into the exported `run_agent.py`.

One question is answered in these steps:
1. `route_skill`: only when the configuration has skills; returns a skill key or None.
2. Retrieval: done by the caller's `SearchKnowledge` (pgvector on the platform, numpy in runner).
3. `build_answer_messages` + the model + `parse_answer_step`: an action request or a final answer.
4. Action loop: at most `MAX_ACTIONS` actions through the caller's `ExecuteAction`, then one more
   answer step without actions.
5. Handoff: a `handoffKey` from the configuration replaces the reply with the rule's message.

Knowledge chunks are written as lines "[K1] text" and action results are sent back as user messages
starting with `protocol.ACTION_RESULT_PREFIX`, which the fake model relies on.
"""

from collections.abc import Callable
from dataclasses import dataclass, field
from typing import Any

from app.shared.ai.protocol import ChatMessage, ChatModel

MAX_ACTIONS = 2
TOP_K_CHUNKS = 8
HISTORY_TURNS = 10
ACTION_RESULT_MAX_CHARS = 4000
TEMPERATURE = 0.2

AgentConfig = dict[str, Any]  # data-model.md, Section 5; validated before it reaches this file


@dataclass(frozen=True)
class KnowledgeChunk:
    label: str  # "K1" ... "K8"
    text: str


@dataclass(frozen=True)
class ConversationTurn:
    question: str
    answer: str


@dataclass(frozen=True)
class ActionRequest:
    action_key: str
    parameters: dict[str, Any]


@dataclass(frozen=True)
class FinalAnswer:
    answer: str
    used_chunks: list[str]
    handoff_key: str | None


AnswerStep = ActionRequest | FinalAnswer


@dataclass(frozen=True)
class ActionOutcome:
    action_key: str
    response: Any
    ok: bool


@dataclass(frozen=True)
class AgentReply:
    answer: str
    skill_key: str | None
    used_chunks: list[str] = field(default_factory=list)
    actions: list[ActionOutcome] = field(default_factory=list)
    handoff_key: str | None = None


# (question, skill_key) -> retrieved chunks, closest first
SearchKnowledge = Callable[[str, str | None], list[KnowledgeChunk]]
# (action configuration, validated parameters) -> outcome; never raises for a failed call
ExecuteAction = Callable[[dict[str, Any], dict[str, Any]], ActionOutcome]


def route_skill(model: ChatModel, config: AgentConfig, question: str) -> str | None:
    """Step 1: ask the model for {"skillKey": ...}; an unknown key counts as None."""
    raise NotImplementedError("agent_core.route_skill is implemented by feature 006")


def build_answer_messages(
    config: AgentConfig,
    skill_key: str | None,
    chunks: list[KnowledgeChunk],
    history: list[ConversationTurn],
    question: str,
    action_results: list[ActionOutcome],
    offer_actions: bool,
) -> list[ChatMessage]:
    """Step 3: build the answer prompt in the order of architecture.md, Section 5.1."""
    raise NotImplementedError("agent_core.build_answer_messages is implemented by feature 006")


def parse_answer_step(data: dict[str, Any], offered_action_keys: set[str]) -> AnswerStep:
    """Step 3: turn the model's JSON object into an action request or a final answer."""
    raise NotImplementedError("agent_core.parse_answer_step is implemented by feature 006")


def validate_action_parameters(
    action: dict[str, Any], parameters: dict[str, Any]
) -> dict[str, Any]:
    """Step 4: required names present, types string/number/boolean, no extra names."""
    raise NotImplementedError("agent_core.validate_action_parameters is implemented by feature 006")


def answer_question(
    model: ChatModel,
    config: AgentConfig,
    history: list[ConversationTurn],
    question: str,
    search: SearchKnowledge,
    execute_action: ExecuteAction,
) -> AgentReply:
    """Steps 1-5 for one question; at most 4 model calls."""
    raise NotImplementedError("agent_core.answer_question is implemented by feature 006")
