"""Agent runtime rules of architecture.md, Section 5.1, tested with fake models."""

import ast
import json
from pathlib import Path
from typing import Any

import pytest

from app.shared.ai import agent_core
from app.shared.ai.agent_core import (
    ActionOutcome,
    ConversationTurn,
    KnowledgeChunk,
    answer_question,
    build_answer_messages,
    parse_answer_step,
    route_skill,
    validate_action_parameters,
)
from app.shared.ai.fake import FakeChatModel
from app.shared.ai.protocol import ACTION_RESULT_PREFIX, ChatMessage, ChatResult, ResponseFormat
from tests.modules.agents.helpers import action, config, skill

CHUNKS = [KnowledgeChunk("K1", "Open 8:00-17:00."), KnowledgeChunk("K2", "Closed on Sunday.")]


class ScriptedModel:
    """Returns the given JSON objects in order and records every prompt."""

    def __init__(self, *replies: dict[str, Any]) -> None:
        self._replies = list(replies)
        self.prompts: list[list[ChatMessage]] = []

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        self.prompts.append(messages)
        data = self._replies.pop(0)
        return ChatResult(content=json.dumps(data), data=data)


class RecordingExecutor:
    def __init__(self) -> None:
        self.calls: list[tuple[str, dict[str, Any]]] = []

    def __call__(self, action: dict[str, Any], parameters: dict[str, Any]) -> ActionOutcome:
        self.calls.append((action["key"], parameters))
        return ActionOutcome(action["key"], action["mockResponse"], ok=True)


def _search(chunks: list[KnowledgeChunk] = CHUNKS) -> Any:
    calls: list[tuple[str, str | None]] = []

    def search(question: str, skill_key: str | None) -> list[KnowledgeChunk]:
        calls.append((question, skill_key))
        return chunks

    search.calls = calls  # type: ignore[attr-defined]
    return search


def _answer(
    text: str = "We open at 8.", used: list[str] | None = None, handoff: str | None = None
) -> dict[str, Any]:
    return {"type": "answer", "answer": text, "usedChunks": used or [], "handoffKey": handoff}


def _action(key: str = "check-slots", parameters: dict[str, Any] | None = None) -> dict[str, Any]:
    return {
        "type": "action",
        "actionKey": key,
        "parameters": {"date": "2026-11-02"} if parameters is None else parameters,
    }


def test_agent_core_imports_only_the_standard_library_and_the_protocol() -> None:
    source = Path(agent_core.__file__).read_text()
    imported = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, ast.ImportFrom) and node.module:
            imported.add(node.module)
        elif isinstance(node, ast.Import):
            imported.update(alias.name for alias in node.names)
    assert {m for m in imported if m.startswith("app")} == {"app.shared.ai.protocol"}
    assert all(
        m.split(".")[0] in {"app", "json", "collections", "dataclasses", "typing"} for m in imported
    )


def test_without_skills_routing_is_skipped() -> None:
    model = ScriptedModel(_answer())
    search = _search()

    reply = answer_question(model, config(), [], "When are you open?", search, RecordingExecutor())

    assert len(model.prompts) == 1
    assert reply.skill_key is None
    assert search.calls == [("When are you open?", None)]


def test_routing_picks_a_known_skill_and_ignores_unknown_keys() -> None:
    with_skills = config(skills=[skill("billing")])

    assert route_skill(ScriptedModel({"skillKey": "billing"}), with_skills, "Price?") == "billing"
    assert route_skill(ScriptedModel({"skillKey": "other"}), with_skills, "Price?") is None
    assert route_skill(ScriptedModel({"skillKey": None}), with_skills, "Hi") is None


def test_selected_skill_is_used_for_search_and_prompt() -> None:
    billing = skill(
        "billing", instructions="Quote prices in USD.", apiActions=[action("price-list")]
    )
    model = ScriptedModel({"skillKey": "billing"}, _answer())
    search = _search()

    reply = answer_question(
        model, config(skills=[billing]), [], "Price?", search, RecordingExecutor()
    )

    assert reply.skill_key == "billing"
    assert search.calls == [("Price?", "billing")]
    prompt = "\n".join(m.content for m in model.prompts[1])
    assert "Quote prices in USD." in prompt
    assert "- price-list:" in prompt and "- check-slots:" in prompt


def test_prompt_order_and_safety() -> None:
    history = [ConversationTurn(f"q{i}", f"a{i}") for i in range(12)]
    messages = build_answer_messages(
        config(), None, CHUNKS, history, "When are you open?", [], offer_actions=True
    )
    system = messages[1].content

    assert messages[0].content.startswith("[agentforge-task:agent-answer]")
    order = ["# Agent", "# Sample answers", "# Handoff rules", "# Actions", "<knowledge>"]
    assert [system.index(part) for part in order] == sorted(system.index(part) for part in order)
    assert "[K1] Open 8:00-17:00." in system
    assert "https://api.example-clinic.com" not in system
    assert "09:00" not in system  # the mock response is never shown to the model
    conversation = [m.content for m in messages[2:]]
    assert conversation[0] == "q2" and conversation[-1] == "When are you open?"
    assert len(conversation) == 21


def test_action_rules_forbid_example_parameter_values() -> None:
    messages = build_answer_messages(
        config(), None, [], [], "Is my booking confirmed?", [], offer_actions=True
    )
    rules = messages[0].content

    assert "Take parameter values only from the user's messages." in rules
    assert "If a required\n  value is missing, ask the user for it" in rules


def test_valid_action_uses_the_executor_then_answers() -> None:
    model = ScriptedModel(_action(), _answer("Free at 09:00."))
    executor = RecordingExecutor()

    reply = answer_question(model, config(), [], "Free slots?", _search(), executor)

    assert executor.calls == [("check-slots", {"date": "2026-11-02"})]
    assert reply.actions == [ActionOutcome("check-slots", {"slots": ["09:00", "14:30"]}, ok=True)]
    result = model.prompts[1][-1].content
    assert result.startswith(f"{ACTION_RESULT_PREFIX} check-slots:")


@pytest.mark.parametrize(
    ("request_data", "message"),
    [
        (_action("delete-everything"), "unknown action"),
        (_action(parameters={"day": "x"}), "invalid parameters: unknown parameters: day"),
        (_action(parameters={}), "invalid parameters: missing required parameter: date"),
        (_action(parameters={"date": 5}), "invalid parameters: parameter date must be a string"),
    ],
    ids=["unknown-key", "extra-name", "missing-required", "wrong-type"],
)
def test_invalid_actions_are_reported_to_the_model_and_not_run(
    request_data: dict[str, Any], message: str
) -> None:
    model = ScriptedModel(request_data, _answer())
    executor = RecordingExecutor()

    reply = answer_question(model, config(), [], "Free slots?", _search(), executor)

    assert executor.calls == []
    assert reply.actions[0].ok is False
    assert reply.actions[0].response == {"error": message}
    assert message in model.prompts[1][-1].content


def test_stops_offering_actions_after_two() -> None:
    model = ScriptedModel(_action(), _action(), _answer())
    executor = RecordingExecutor()

    reply = answer_question(model, config(), [], "Free slots?", _search(), executor)

    assert len(executor.calls) == 2
    assert len(model.prompts) == 3
    assert "# Actions" not in model.prompts[2][1].content
    assert len(reply.actions) == 2


def test_an_action_in_the_final_step_breaks_the_protocol() -> None:
    model = ScriptedModel(_action(), _action(), _action())

    with pytest.raises(agent_core.AgentProtocolError):
        answer_question(model, config(), [], "Free slots?", _search(), RecordingExecutor())


def test_handoff_replaces_the_answer() -> None:
    model = ScriptedModel(_answer("Take aspirin.", handoff="medical-advice"))

    reply = answer_question(
        model, config(), [], "What should I take?", _search(), RecordingExecutor()
    )

    assert reply.answer == "A nurse will contact you shortly."
    assert reply.handoff_key == "medical-advice"


def test_unknown_handoff_key_is_ignored() -> None:
    model = ScriptedModel(_answer("We open at 8.", handoff="not-a-rule"))

    reply = answer_question(model, config(), [], "Hours?", _search(), RecordingExecutor())

    assert (reply.answer, reply.handoff_key) == ("We open at 8.", None)


def test_only_existing_chunks_become_citations() -> None:
    model = ScriptedModel(_answer(used=["K2", "K9", "K2", 3]))  # type: ignore[list-item]

    reply = answer_question(model, config(), [], "Sunday?", _search(), RecordingExecutor())

    assert reply.used_chunks == ["K2"]


@pytest.mark.parametrize(
    "data",
    [{"type": "answer", "answer": ""}, {"type": "other"}, {"answer": "x"}],
)
def test_malformed_answers_break_the_protocol(data: dict[str, Any]) -> None:
    with pytest.raises(agent_core.AgentProtocolError):
        parse_answer_step(data, {"check-slots"})


def test_optional_parameters_may_be_left_out() -> None:
    optional = action(
        parameters=[
            {"name": "date", "type": "string", "required": True},
            {"name": "count", "type": "number", "required": False},
            {"name": "urgent", "type": "boolean", "required": False},
        ]
    )

    assert validate_action_parameters(optional, {"date": "d"}) == {"date": "d"}
    assert validate_action_parameters(optional, {"date": "d", "count": 2, "urgent": True}) == {
        "date": "d",
        "count": 2,
        "urgent": True,
    }
    with pytest.raises(ValueError, match="count must be a number"):
        validate_action_parameters(optional, {"date": "d", "count": True})


def test_the_shared_fake_model_follows_the_protocol() -> None:
    reply = answer_question(
        FakeChatModel(),
        config(skills=[skill("billing")]),
        [],
        "[skill:billing] [action:check-slots] [handoff:medical-advice] Hello",
        _search(),
        RecordingExecutor(),
    )

    assert reply.skill_key == "billing"
    # The fake asks for the action without its required parameter, so it is not run.
    assert reply.actions[0].ok is False
    assert reply.handoff_key == "medical-advice"
