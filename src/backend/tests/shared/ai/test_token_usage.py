"""Token usage of model calls (research R5 of specs/009-delivery-reviews): reported per call by the
models, summed per answer by `agent_core`, and logged once per call on the platform key."""

import logging
from types import SimpleNamespace
from typing import Any, cast

import pytest
from openai import OpenAI
from pydantic import SecretStr

from app.shared.ai import agent_core
from app.shared.ai.fake import FAKE_COMPLETION_TOKENS, FAKE_PROMPT_TOKENS, FakeChatModel
from app.shared.ai.live import LiveChatModel
from app.shared.ai.protocol import (
    ChatMessage,
    ChatResult,
    ProviderCredentials,
    ResponseFormat,
    task_header,
)
from app.shared.config import get_settings

MESSAGES = [
    ChatMessage("system", f"{task_header('agent-answer')}\nRules."),
    ChatMessage("user", "What is the secret recipe?"),
]


class StubCompletions:
    """Replies are (content, usage) pairs; usage None means the provider sent no usage."""

    def __init__(self, replies: list[tuple[str, tuple[int, int] | None]]) -> None:
        self.replies = replies

    def create(self, **kwargs: Any) -> SimpleNamespace:
        content, usage = self.replies.pop(0)
        message = SimpleNamespace(content=content)
        usage_object = (
            None
            if usage is None
            else SimpleNamespace(prompt_tokens=usage[0], completion_tokens=usage[1])
        )
        return SimpleNamespace(choices=[SimpleNamespace(message=message)], usage=usage_object)


def _live(*replies: tuple[str, tuple[int, int] | None], builder: bool = False) -> LiveChatModel:
    client = SimpleNamespace(chat=SimpleNamespace(completions=StubCompletions(list(replies))))
    settings = get_settings().model_copy(
        update={
            "ai_base_url": "https://ai.example.test/v1",
            "ai_model": "test-model",
            "ai_api_key": SecretStr("test-key"),
        }
    )
    credentials = (
        ProviderCredentials("https://builder.example.test/v1", "builder-key", "m")
        if builder
        else None
    )
    return LiveChatModel(settings, client=cast(OpenAI, client), credentials=credentials)


# ------------------------------------------------------------------ models


def test_fake_model_reports_fixed_token_counts() -> None:
    result = FakeChatModel().complete(MESSAGES, response_format="json")

    assert (result.prompt_tokens, result.completion_tokens) == (
        FAKE_PROMPT_TOKENS,
        FAKE_COMPLETION_TOKENS,
    )


def test_live_model_reads_the_usage_of_the_provider() -> None:
    model = _live(("Hello", (120, 30)))

    result = model.complete(MESSAGES)

    assert (result.prompt_tokens, result.completion_tokens) == (120, 30)


def test_live_model_adds_the_usage_of_the_json_repair_call() -> None:
    model = _live(("not json", (100, 10)), ('{"type": "answer"}', (150, 20)))

    result = model.complete(MESSAGES, response_format="json")

    assert (result.prompt_tokens, result.completion_tokens) == (250, 30)


@pytest.mark.parametrize(
    "replies",
    [
        [("Hello", None)],
        [("not json", (100, 10)), ('{"type": "answer"}', None)],
    ],
)
def test_missing_usage_gives_no_count(replies: list[tuple[str, tuple[int, int] | None]]) -> None:
    model = _live(*replies)

    result = model.complete(MESSAGES, response_format="json" if len(replies) > 1 else "text")

    assert (result.prompt_tokens, result.completion_tokens) == (None, None)


def test_platform_key_logs_one_line_per_call_without_text(caplog: pytest.LogCaptureFixture) -> None:
    model = _live(("not json", (100, 10)), ('{"type": "answer"}', (150, 20)))

    with caplog.at_level(logging.INFO, logger="app.shared.ai.live"):
        model.complete(MESSAGES, response_format="json")

    lines = [r.getMessage() for r in caplog.records if r.getMessage().startswith("AI call")]
    assert lines == [
        "AI call: task=agent-answer prompt_tokens=100 completion_tokens=10",
        "AI call: task=agent-answer prompt_tokens=150 completion_tokens=20",
    ]
    assert "secret recipe" not in caplog.text


def test_builder_key_calls_are_not_logged(caplog: pytest.LogCaptureFixture) -> None:
    model = _live(("Hello", (120, 30)), builder=True)

    with caplog.at_level(logging.INFO, logger="app.shared.ai.live"):
        model.complete(MESSAGES)

    assert not [r for r in caplog.records if r.getMessage().startswith("AI call")]


# ------------------------------------------------------------------ agent_core sums


class CountingModel:
    """Wraps the fake model and replaces the counts of chosen calls (1-based) with None."""

    def __init__(self, missing_calls: set[int] | None = None) -> None:
        self.calls = 0
        self.missing_calls = missing_calls or set()

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        self.calls += 1
        result = FakeChatModel().complete(messages, response_format)
        if self.calls in self.missing_calls:
            return ChatResult(content=result.content, data=result.data)
        return result


CONFIG: dict[str, Any] = {
    "name": "Bakery bot",
    "instructions": "Answer about cakes.",
    "sampleAnswers": [],
    "handoffRules": [],
    "apiActions": [
        {
            "key": "check-order",
            "name": "Check order",
            "description": "Order status",
            "method": "GET",
            "url": "https://api.example.test/orders",
            "parameters": [],
            "mockResponse": {"status": "ready"},
        }
    ],
    "skills": [
        {
            "key": "orders",
            "name": "Orders",
            "whenToUse": "Order questions",
            "instructions": "",
            "documentIds": [],
            "apiActions": [],
        }
    ],
}


def _execute(action: dict[str, Any], parameters: dict[str, Any]) -> agent_core.ActionOutcome:
    return agent_core.ActionOutcome(action["key"], {"status": "ready"}, ok=True)


def _answer(model: CountingModel) -> agent_core.AgentReply:
    return agent_core.answer_question(
        model,
        CONFIG,
        [],
        "Where is my order? [skill:orders] [action:check-order]",
        lambda question, skill_key: [],
        _execute,
    )


def test_agent_core_sums_the_tokens_of_every_call_of_one_answer() -> None:
    model = CountingModel()

    reply = _answer(model)

    assert model.calls == 3  # skill routing, the action step, the final answer
    assert reply.prompt_tokens == 3 * FAKE_PROMPT_TOKENS
    assert reply.completion_tokens == 3 * FAKE_COMPLETION_TOKENS


def test_one_call_without_usage_makes_the_answer_total_unknown() -> None:
    reply = _answer(CountingModel(missing_calls={2}))

    assert (reply.prompt_tokens, reply.completion_tokens) == (None, None)


class ScriptedModel:
    """Returns the given JSON objects in order, each with its own token counts."""

    def __init__(self, steps: list[tuple[dict[str, Any], int, int]]) -> None:
        self.steps = steps

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        data, prompt_tokens, completion_tokens = self.steps.pop(0)
        return ChatResult(
            content="{}",
            data=data,
            prompt_tokens=prompt_tokens,
            completion_tokens=completion_tokens,
        )


def test_routing_two_actions_and_the_final_step_are_all_counted() -> None:
    action_step = {"type": "action", "actionKey": "check-order", "parameters": {}}
    model = ScriptedModel(
        [
            ({"skillKey": "orders"}, 10, 1),
            (action_step, 20, 2),
            (action_step, 30, 3),
            ({"type": "answer", "answer": "Ready.", "usedChunks": [], "handoffKey": None}, 40, 4),
        ]
    )

    reply = agent_core.answer_question(
        model, CONFIG, [], "Where is my order?", lambda question, skill_key: [], _execute
    )

    assert model.steps == []
    assert len(reply.actions) == 2
    assert (reply.prompt_tokens, reply.completion_tokens) == (100, 10)
