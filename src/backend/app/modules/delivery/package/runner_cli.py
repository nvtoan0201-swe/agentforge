"""Command-line wrapper of the exported `run_agent.py` (architecture.md, Section 5.2).

This file is not imported by the platform. `builder.py` appends it to `protocol.py`,
`json_output.py`, `agent_core.py` and the action rules of `shared/net.py` to form one
self-contained `run_agent.py`, removing the `app.` imports below. It must therefore refer to those
names directly, import nothing else from `app` and parse as Python 3.10 (research R14).

The runner reads `agent.json` and `knowledge/index.json` next to it and the client's provider from
`.env` (`AI_BASE_URL`, `AI_API_KEY`, `AI_MODEL`). Questions are embedded locally with the model
named in the index and compared with numpy; live actions use `call_action`, with the same outbound
rules as the platform.
"""

import argparse
import json
import os
import sys
from pathlib import Path
from typing import Any

import numpy as np
from dotenv import load_dotenv
from fastembed import TextEmbedding
from openai import OpenAI, OpenAIError

from app.shared.ai.agent_core import (
    TEMPERATURE,
    TOP_K_CHUNKS,
    ActionOutcome,
    AgentConfig,
    AgentProtocolError,
    ConversationTurn,
    KnowledgeChunk,
    answer_question,
)
from app.shared.ai.json_output import (
    JSON_ONLY_INSTRUCTION,
    JSON_REPAIR_INSTRUCTION,
    extract_first_json_object,
)
from app.shared.ai.protocol import ChatMessage, ChatResult, ResponseFormat
from app.shared.net import ActionCallError, call_action

PACKAGE_DIR = Path(__file__).resolve().parent
PROVIDER_VARIABLES = ("AI_BASE_URL", "AI_API_KEY", "AI_MODEL")
PROVIDER_TIMEOUT_SECONDS = 30.0
MAX_OUTPUT_TOKENS = 800
EXIT_WORDS = {"exit", "quit"}


class ProviderChatModel:
    """The client's OpenAI-compatible provider, with the JSON rules of the platform's gateway:
    a JSON-only instruction, the first JSON object of the reply, and one repair request."""

    def __init__(self, base_url: str, api_key: str, model: str) -> None:
        self._model = model
        self._client = OpenAI(
            base_url=base_url, api_key=api_key, timeout=PROVIDER_TIMEOUT_SECONDS, max_retries=1
        )

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        if response_format == "text":
            return ChatResult(content=self._call(messages))
        prompt = _with_json_instruction(messages)
        reply = self._call(prompt)
        data = extract_first_json_object(reply)
        if data is None:
            repair = [
                *prompt,
                ChatMessage("assistant", reply),
                ChatMessage("user", JSON_REPAIR_INSTRUCTION),
            ]
            reply = self._call(repair)
            data = extract_first_json_object(reply)
        if data is None:
            raise AgentProtocolError("the model did not reply with a JSON object")
        return ChatResult(content=reply, data=data)

    def _call(self, messages: list[ChatMessage]) -> str:
        params = [{"role": m.role, "content": m.content} for m in messages]
        response = self._client.chat.completions.create(
            model=self._model,
            messages=params,  # type: ignore[arg-type]  # roles are valid literals
            temperature=TEMPERATURE,
            max_tokens=MAX_OUTPUT_TOKENS,
        )
        content = response.choices[0].message.content if response.choices else None
        if not content:
            raise AgentProtocolError("the model returned an empty reply")
        return content


class KnowledgeIndex:
    """Cosine search over the chunks of `knowledge/index.json`."""

    def __init__(self, index: dict[str, Any], config: AgentConfig) -> None:
        self._config = config
        self._chunks: list[dict[str, Any]] = index["chunks"]
        vectors = np.array([chunk["embedding"] for chunk in self._chunks], dtype=np.float32)
        self._vectors = _normalized(vectors.reshape(len(self._chunks), -1))
        self._embedder: Any = None
        self._model_name: str = index["embeddingModel"]

    def search(self, question: str, skill_key: str | None) -> list[KnowledgeChunk]:
        allowed = self._document_ids(skill_key)
        positions = [i for i, c in enumerate(self._chunks) if c["documentId"] in allowed]
        if not positions:
            return []
        scores = self._vectors[positions] @ self._embed(question)
        best = [positions[i] for i in np.argsort(-scores)[:TOP_K_CHUNKS]]
        return [
            KnowledgeChunk(f"K{rank}", self._chunks[position]["content"])
            for rank, position in enumerate(best, start=1)
        ]

    def file_name(self, text: str) -> str | None:
        return next((c["fileName"] for c in self._chunks if c["content"] == text), None)

    def _document_ids(self, skill_key: str | None) -> set[str]:
        ids = set(self._config.get("documentIds") or [])
        for skill in self._config.get("skills") or []:
            if skill["key"] == skill_key:
                ids.update(skill.get("documentIds") or [])
        return ids

    def _embed(self, text: str) -> Any:
        if self._embedder is None:
            cache_dir = os.environ.get("FASTEMBED_CACHE_PATH", str(PACKAGE_DIR / ".fastembed"))
            self._embedder = TextEmbedding(model_name=self._model_name, cache_dir=cache_dir)
        [vector] = list(self._embedder.embed([text]))
        return _normalized(np.asarray(vector, dtype=np.float32).reshape(1, -1))[0]


class Agent:
    def __init__(
        self, model: ProviderChatModel, config: AgentConfig, index: KnowledgeIndex
    ) -> None:
        self._model = model
        self._config = config
        self._index = index
        self._history: list[ConversationTurn] = []
        self._chunks: dict[str, str] = {}

    def ask(self, question: str) -> str:
        reply = answer_question(
            self._model, self._config, self._history, question, self._search, _run_action
        )
        self._history.append(ConversationTurn(question, reply.answer))
        sources = [self._index.file_name(self._chunks[label]) for label in reply.used_chunks]
        names = list(dict.fromkeys(name for name in sources if name))
        return reply.answer + (f"\nSources: {', '.join(names)}" if names else "")

    def _search(self, question: str, skill_key: str | None) -> list[KnowledgeChunk]:
        chunks = self._index.search(question, skill_key)
        self._chunks = {chunk.label: chunk.text for chunk in chunks}
        return chunks


def _run_action(action: dict[str, Any], parameters: dict[str, Any]) -> ActionOutcome:
    """Call the action's URL; a refused or failed call is reported to the model as unavailable."""
    try:
        response = call_action(action["method"], action["url"], parameters)
    except ActionCallError as exc:
        sys.stderr.write(f"Action {action['key']} failed: {exc}\n")
        return ActionOutcome(action["key"], {"error": "unavailable"}, ok=False)
    return ActionOutcome(action["key"], response, ok=True)


def _with_json_instruction(messages: list[ChatMessage]) -> list[ChatMessage]:
    for position, message in enumerate(messages):
        if message.role == "system":
            updated = ChatMessage("system", f"{message.content}\n\n{JSON_ONLY_INSTRUCTION}")
            return [*messages[:position], updated, *messages[position + 1 :]]
    return [ChatMessage("system", JSON_ONLY_INSTRUCTION), *messages]


def _normalized(vectors: Any) -> Any:
    norms = np.linalg.norm(vectors, axis=1, keepdims=True)
    return vectors / np.where(norms == 0, 1.0, norms)


def _load_agent() -> Agent:
    load_dotenv(PACKAGE_DIR / ".env")
    missing = [name for name in PROVIDER_VARIABLES if not os.environ.get(name)]
    if missing:
        raise SystemExit(f"Set {', '.join(missing)} in {PACKAGE_DIR / '.env'} (see .env.example).")
    config = json.loads((PACKAGE_DIR / "agent.json").read_text(encoding="utf-8"))
    index = json.loads((PACKAGE_DIR / "knowledge" / "index.json").read_text(encoding="utf-8"))
    model = ProviderChatModel(
        os.environ["AI_BASE_URL"], os.environ["AI_API_KEY"], os.environ["AI_MODEL"]
    )
    return Agent(model, config, KnowledgeIndex(index, config))


def _answer(agent: Agent, question: str) -> bool:
    """Write the answer, or the reason there is none; True when the agent answered."""
    try:
        sys.stdout.write(agent.ask(question) + "\n")
        return True
    except (OpenAIError, AgentProtocolError) as exc:
        sys.stderr.write(f"The AI provider could not answer: {type(exc).__name__}: {exc}\n")
        return False


def _chat(agent: Agent) -> None:
    sys.stdout.write("Type your question, or 'exit' to stop.\n")
    while True:
        try:
            question = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            sys.stdout.write("\n")
            return
        if question.lower() in EXIT_WORDS:
            return
        if question:
            sys.stdout.write("Agent: ")
            _answer(agent, question)


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the exported AgentForge agent.")
    parser.add_argument("--question", help="answer one question and exit")
    arguments = parser.parse_args()
    agent = _load_agent()
    if arguments.question is None:
        _chat(agent)
    elif not _answer(agent, arguments.question):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
