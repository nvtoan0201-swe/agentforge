"""The live model with a stand-in for the OpenAI client; no network call is made."""

from types import SimpleNamespace
from typing import Any, cast

import httpx2  # the HTTP client used by the openai SDK
import pytest
from openai import (
    APITimeoutError,
    AuthenticationError,
    InternalServerError,
    NotFoundError,
    OpenAI,
    PermissionDeniedError,
    RateLimitError,
)
from pydantic import SecretStr

from app.shared.ai.json_output import JSON_ONLY_INSTRUCTION, JSON_REPAIR_INSTRUCTION
from app.shared.ai.live import LiveChatModel
from app.shared.ai.protocol import ChatMessage, ProviderCredentials
from app.shared.config import Settings, get_settings
from app.shared.errors import AppError

_REQUEST = httpx2.Request("POST", "https://ai.example.test/v1/chat/completions")


def _status_error(cls: type[Exception], status: int) -> Exception:
    response = httpx2.Response(status, request=_REQUEST)
    return cls("error", response=response, body=None)  # type: ignore[call-arg]


class StubCompletions:
    def __init__(self, replies: list[str | Exception]) -> None:
        self.replies = replies
        self.calls: list[dict[str, Any]] = []

    def create(self, **kwargs: Any) -> SimpleNamespace:
        self.calls.append(kwargs)
        reply = self.replies.pop(0)
        if isinstance(reply, Exception):
            raise reply
        message = SimpleNamespace(content=reply)
        return SimpleNamespace(choices=[SimpleNamespace(message=message)])


def _model(*replies: str | Exception) -> tuple[LiveChatModel, StubCompletions]:
    completions = StubCompletions(list(replies))
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    settings: Settings = get_settings().model_copy(
        update={
            "ai_base_url": "https://ai.example.test/v1",
            "ai_model": "test-model",
            "ai_api_key": SecretStr("test-key"),
            "ai_max_output_tokens": 800,
        }
    )
    return LiveChatModel(settings, client=cast(OpenAI, client)), completions


MESSAGES = [ChatMessage("system", "Rules."), ChatMessage("user", "Question?")]


def test_text_reply_is_returned_with_agreed_parameters() -> None:
    model, completions = _model("Hello")

    result = model.complete(MESSAGES)

    assert result.content == "Hello"
    call = completions.calls[0]
    assert (call["model"], call["temperature"], call["max_tokens"]) == ("test-model", 0.2, 800)


def test_json_mode_adds_the_instruction_and_parses_json_inside_text() -> None:
    model, completions = _model('Here you go: {"skillKey": "billing"} Thanks!')

    result = model.complete(MESSAGES, response_format="json")

    assert result.data == {"skillKey": "billing"}
    system_prompt = completions.calls[0]["messages"][0]["content"]
    assert system_prompt.endswith(JSON_ONLY_INSTRUCTION)
    assert "response_format" not in completions.calls[0]


def test_invalid_json_is_repaired_once() -> None:
    model, completions = _model("not json", '{"ok": true}')

    result = model.complete(MESSAGES, response_format="json")

    assert result.data == {"ok": True}
    assert completions.calls[1]["messages"][-1]["content"] == JSON_REPAIR_INSTRUCTION


def test_invalid_json_twice_raises_ai_provider_error() -> None:
    model, _ = _model("not json", "still not json")

    with pytest.raises(AppError) as error:
        model.complete(MESSAGES, response_format="json")
    assert error.value.code == "AI_PROVIDER_ERROR"


def test_timeout_is_retried_once() -> None:
    model, completions = _model(APITimeoutError(request=_REQUEST), "Hello")

    assert model.complete(MESSAGES).content == "Hello"
    assert len(completions.calls) == 2


def test_two_timeouts_raise_ai_provider_timeout() -> None:
    model, _ = _model(APITimeoutError(request=_REQUEST), APITimeoutError(request=_REQUEST))

    with pytest.raises(AppError) as error:
        model.complete(MESSAGES)
    assert error.value.code == "AI_PROVIDER_TIMEOUT"


def test_server_error_is_retried_once_then_fails() -> None:
    model, completions = _model(
        _status_error(InternalServerError, 503), _status_error(InternalServerError, 502)
    )

    with pytest.raises(AppError) as error:
        model.complete(MESSAGES)
    assert error.value.code == "AI_PROVIDER_ERROR"
    assert len(completions.calls) == 2


def test_client_error_is_not_retried() -> None:
    model, completions = _model(_status_error(AuthenticationError, 401), "unused")

    with pytest.raises(AppError) as error:
        model.complete(MESSAGES)
    assert error.value.code == "AI_PROVIDER_ERROR"
    assert len(completions.calls) == 1


def _builder_model(*replies: str | Exception) -> tuple[LiveChatModel, StubCompletions]:
    completions = StubCompletions(list(replies))
    client = SimpleNamespace(chat=SimpleNamespace(completions=completions))
    credentials = ProviderCredentials("https://builder.example.test/v1", "sk-builder", "own-model")
    model = LiveChatModel(get_settings(), client=cast(OpenAI, client), credentials=credentials)
    return model, completions


def test_builder_credentials_choose_the_builder_model() -> None:
    model, completions = _builder_model("Hello")

    model.complete(MESSAGES)

    assert completions.calls[0]["model"] == "own-model"


@pytest.mark.parametrize(
    ("error_class", "status"),
    [
        (AuthenticationError, 401),
        (PermissionDeniedError, 403),
        (NotFoundError, 404),
        (RateLimitError, 429),
    ],
)
def test_refusal_of_a_builder_key_raises_ai_key_rejected(
    error_class: type[Exception], status: int
) -> None:
    model, completions = _builder_model(_status_error(error_class, status), "unused")

    with pytest.raises(AppError) as error:
        model.complete(MESSAGES)
    assert error.value.code == "AI_KEY_REJECTED"
    assert len(completions.calls) == 1


def test_builder_client_does_not_follow_redirects() -> None:
    credentials = ProviderCredentials("https://builder.example.test/v1", "sk-builder", "own-model")
    model = LiveChatModel(get_settings(), credentials=credentials)

    assert model._client._client.follow_redirects is False


def test_credentials_repr_hides_the_key() -> None:
    credentials = ProviderCredentials("https://builder.example.test/v1", "sk-secret", "own-model")

    assert "sk-secret" not in repr(credentials)
