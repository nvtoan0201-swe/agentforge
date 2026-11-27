"""Deterministic fake AI used in development and in every automated test (`AI_MODE=fake`).

The fake chooses its answer from the task header of the prompt (`protocol.task_header`) and follows
the JSON protocol of architecture.md, Section 5.1. Test questions can steer the agent answer:

- `[skill:<key>]` in the question: skill routing returns that key;
- `[action:<key>]` in the question: the first answer step asks for that action (no parameters);
- `[handoff:<key>]` in the question: the answer names that handoff rule.
"""

import hashlib
import json
import math
import re
from typing import Any

from app.shared.ai.protocol import (
    ACTION_RESULT_PREFIX,
    EMBEDDING_DIMENSIONS,
    ChatMessage,
    ChatResult,
    ResponseFormat,
)

FAKE_TEXT_ANSWER = "This is a fixed answer from the fake AI model."
# Fixed token counts of every fake call, so that tests can check how answers sum them.
FAKE_PROMPT_TOKENS = 100
FAKE_COMPLETION_TOKENS = 20
FAKE_NO_KNOWLEDGE_ANSWER = "I could not find the answer in the documents I was given."

FAKE_FOLLOW_UP_QUESTIONS = [
    "Who will use the agent, and in which language?",
    "Which documents can you share for the agent to answer from?",
    "When should the agent hand the conversation over to a person?",
]

FAKE_BRIEF: dict[str, Any] = {
    "goal": "Answer common customer questions from the business's own documents.",
    "requiredDocuments": ["Frequently asked questions", "Price list"],
    "sampleQuestions": ["What are your opening hours?", "How much does a consultation cost?"],
    "scope": "Answer questions about services, prices and opening hours.",
    "outOfScope": ["Payments", "Medical or legal advice"],
}

FAKE_BRIEF_RESPONSE: dict[str, Any] = {
    "suggestedTitle": "Customer support assistant",
    "brief": FAKE_BRIEF,
}

_TASK_PATTERN = re.compile(r"\[agentforge-task:([a-z-]+)\]")
_CHUNK_PATTERN = re.compile(r"^\[(K\d+)\]\s*(.+)$", re.MULTILINE)


def _marker(name: str, text: str) -> str | None:
    match = re.search(rf"\[{name}:([a-z0-9-]+)\]", text)
    return match.group(1) if match else None


class FakeChatModel:
    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        data = self._answer(messages)
        if response_format == "text":
            content = FAKE_TEXT_ANSWER if data is None else json.dumps(data)
            return _result(content, None)
        payload = data if data is not None else {"answer": FAKE_TEXT_ANSWER}
        return _result(json.dumps(payload), payload)

    def _answer(self, messages: list[ChatMessage]) -> dict[str, Any] | None:
        system_text = "\n".join(m.content for m in messages if m.role == "system")
        task_match = _TASK_PATTERN.search(system_text)
        task = task_match.group(1) if task_match else None
        if task == "follow-up-questions":
            return {"questions": list(FAKE_FOLLOW_UP_QUESTIONS)}
        if task == "brief":
            return dict(FAKE_BRIEF_RESPONSE)
        if task == "skill-routing":
            return {"skillKey": _marker("skill", _question(messages))}
        if task == "agent-answer":
            return _agent_answer(messages)
        return None


def _result(content: str, data: dict[str, Any] | None) -> ChatResult:
    return ChatResult(
        content=content,
        data=data,
        prompt_tokens=FAKE_PROMPT_TOKENS,
        completion_tokens=FAKE_COMPLETION_TOKENS,
    )


def _question(messages: list[ChatMessage]) -> str:
    for message in reversed(messages):
        if message.role == "user" and not message.content.startswith(ACTION_RESULT_PREFIX):
            return message.content
    return ""


def _agent_answer(messages: list[ChatMessage]) -> dict[str, Any]:
    question = _question(messages)
    has_action_result = any(m.content.startswith(ACTION_RESULT_PREFIX) for m in messages)
    action_key = _marker("action", question)
    if action_key and not has_action_result:
        return {"type": "action", "actionKey": action_key, "parameters": {}}
    chunks = _CHUNK_PATTERN.findall("\n".join(m.content for m in messages))
    if chunks:
        label, text = chunks[0]
        answer, used = f"According to the documents: {text.strip()}", [label]
    else:
        answer, used = FAKE_NO_KNOWLEDGE_ANSWER, []
    if has_action_result:
        answer += " The action returned a result."
    return {
        "type": "answer",
        "answer": answer,
        "usedChunks": used,
        "handoffKey": _marker("handoff", question),
    }


class FakeEmbedder:
    """Deterministic unit vectors derived from a hash of the text; for tests only. Equal texts get
    equal vectors, but similar texts are not close to each other."""

    def embed(self, texts: list[str]) -> list[list[float]]:
        return [_hash_vector(text) for text in texts]


def _hash_vector(text: str) -> list[float]:
    digest = b""
    counter = 0
    while len(digest) < EMBEDDING_DIMENSIONS:
        digest += hashlib.sha256(f"{counter}:{text}".encode()).digest()
        counter += 1
    values = [byte / 255 - 0.5 for byte in digest[:EMBEDDING_DIMENSIONS]]
    norm = math.sqrt(sum(v * v for v in values)) or 1.0
    return [v / norm for v in values]
