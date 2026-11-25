"""Live chat model: the OpenCode Go OpenAI-compatible API through the `openai` SDK, or the
OpenAI-compatible provider of a builder for the agent preview (ADR-011).

Rules (architecture.md, Section 5): 30 s timeout, one retry on timeout or HTTP 5xx,
`AI_MAX_OUTPUT_TOKENS`, temperature 0.2. The provider's JSON mode is not used: the JSON-only
instruction is added to the prompt, the first JSON object of the reply is parsed, and the model is
asked once to repair an invalid reply. Prompts, replies and keys are never logged.

With a builder's credentials, redirects are not followed and a refusal by the provider (bad key,
unknown model, no credit) raises AI_KEY_REJECTED, so the builder knows to fix their settings.
"""

import logging
import re
from typing import Any

from openai import (
    APITimeoutError,
    AuthenticationError,
    DefaultHttpx2Client,
    InternalServerError,
    NotFoundError,
    OpenAI,
    OpenAIError,
    PermissionDeniedError,
    RateLimitError,
)
from openai.types.chat import ChatCompletionMessageParam

from app.shared.ai.json_output import (
    JSON_ONLY_INSTRUCTION,
    JSON_REPAIR_INSTRUCTION,
    extract_first_json_object,
)
from app.shared.ai.protocol import ChatMessage, ChatResult, ProviderCredentials, ResponseFormat
from app.shared.config import Settings
from app.shared.errors import AppError

logger = logging.getLogger(__name__)

# (prompt tokens, completion tokens) of one or more calls; None when the provider reports no usage.
Usage = tuple[int, int] | None

_TASK_PATTERN = re.compile(r"\[agentforge-task:([a-z-]+)\]")

TEMPERATURE = 0.2
MAX_ATTEMPTS = 2  # the first call and one retry
KEY_REFUSALS = (AuthenticationError, PermissionDeniedError, NotFoundError, RateLimitError)


class LiveChatModel:
    def __init__(
        self,
        settings: Settings,
        client: OpenAI | None = None,
        credentials: ProviderCredentials | None = None,
    ) -> None:
        """Uses the platform's provider, or the builder's provider when `credentials` is given."""
        self._max_tokens = settings.ai_max_output_tokens
        self._builder_key = credentials is not None
        if credentials is not None:
            self._model = credentials.model
            self._client = client or OpenAI(
                base_url=credentials.base_url,
                api_key=credentials.api_key,
                timeout=settings.ai_timeout_seconds,
                max_retries=0,
                http_client=DefaultHttpx2Client(follow_redirects=False),
            )
            return
        if not (settings.ai_base_url and settings.ai_api_key and settings.ai_model):
            raise ValueError("AI_MODE=live requires AI_BASE_URL, AI_API_KEY and AI_MODEL")
        self._model = settings.ai_model
        self._client = client or OpenAI(
            base_url=settings.ai_base_url,
            api_key=settings.ai_api_key.get_secret_value(),
            timeout=settings.ai_timeout_seconds,
            max_retries=0,
        )

    def complete(
        self, messages: list[ChatMessage], response_format: ResponseFormat = "text"
    ) -> ChatResult:
        if response_format == "text":
            reply, usage = self._call(messages)
            return _result(reply, None, usage)
        prompt = _with_json_instruction(messages)
        reply, usage = self._call(prompt)
        data = extract_first_json_object(reply)
        if data is None:
            logger.warning("AI reply was not valid JSON; asking the model to repair it")
            repair_prompt = [
                *prompt,
                ChatMessage("assistant", reply),
                ChatMessage("user", JSON_REPAIR_INSTRUCTION),
            ]
            reply, repair_usage = self._call(repair_prompt)
            usage = add_usage(usage, repair_usage)
            data = extract_first_json_object(reply)
        if data is None:
            logger.error("AI reply was not valid JSON after one repair attempt")
            raise AppError("AI_PROVIDER_ERROR")
        return _result(reply, data, usage)

    def _call(self, messages: list[ChatMessage]) -> tuple[str, Usage]:
        for attempt in range(1, MAX_ATTEMPTS + 1):
            try:
                return self._create_completion(messages)
            except (APITimeoutError, InternalServerError) as exc:
                logger.warning(
                    "AI provider call failed (attempt %d): %s", attempt, type(exc).__name__
                )
                if attempt == MAX_ATTEMPTS:
                    code = (
                        "AI_PROVIDER_TIMEOUT"
                        if isinstance(exc, APITimeoutError)
                        else ("AI_PROVIDER_ERROR")
                    )
                    raise AppError(code) from exc
            except KEY_REFUSALS as exc:
                logger.warning("AI provider refused the call: %s", type(exc).__name__)
                code = "AI_KEY_REJECTED" if self._builder_key else "AI_PROVIDER_ERROR"
                raise AppError(code) from exc
            except OpenAIError as exc:
                logger.error("AI provider call failed: %s", type(exc).__name__)
                raise AppError("AI_PROVIDER_ERROR") from exc
        raise AssertionError("unreachable")

    def _create_completion(self, messages: list[ChatMessage]) -> tuple[str, Usage]:
        params: list[ChatCompletionMessageParam] = [
            {"role": m.role, "content": m.content}  # type: ignore[misc]  # role is a valid literal
            for m in messages
        ]
        response = self._client.chat.completions.create(
            model=self._model,
            messages=params,
            temperature=TEMPERATURE,
            max_tokens=self._max_tokens,
        )
        content = response.choices[0].message.content if response.choices else None
        if not content:
            logger.error("AI provider returned an empty reply")
            raise AppError("AI_PROVIDER_ERROR")
        usage = _usage_of(response)
        if not self._builder_key:
            _log_platform_call(messages, usage)
        return content, usage


def add_usage(first: Usage, second: Usage) -> Usage:
    """The sum of two counts; unknown when either is unknown."""
    if first is None or second is None:
        return None
    return first[0] + second[0], first[1] + second[1]


def _result(reply: str, data: dict[str, Any] | None, usage: Usage) -> ChatResult:
    prompt_tokens, completion_tokens = usage if usage is not None else (None, None)
    return ChatResult(
        content=reply,
        data=data,
        prompt_tokens=prompt_tokens,
        completion_tokens=completion_tokens,
    )


def _usage_of(response: Any) -> Usage:
    """(prompt tokens, completion tokens) of an OpenAI-compatible reply, None when absent."""
    usage = getattr(response, "usage", None)
    prompt = getattr(usage, "prompt_tokens", None)
    completion = getattr(usage, "completion_tokens", None)
    if isinstance(prompt, int) and isinstance(completion, int):
        return prompt, completion
    return None


def _log_platform_call(messages: list[ChatMessage], usage: Usage) -> None:
    """One line per call on the platform key (architecture.md, Section 5.3): task and token
    counts only, never prompt or reply text."""
    system_text = "\n".join(m.content for m in messages if m.role == "system")
    match = _TASK_PATTERN.search(system_text)
    prompt_tokens, completion_tokens = usage if usage is not None else (None, None)
    logger.info(
        "AI call: task=%s prompt_tokens=%s completion_tokens=%s",
        match.group(1) if match else "unknown",
        prompt_tokens,
        completion_tokens,
    )


def _with_json_instruction(messages: list[ChatMessage]) -> list[ChatMessage]:
    """Append the JSON-only instruction to the first system message (or add one)."""
    for index, message in enumerate(messages):
        if message.role == "system":
            updated = ChatMessage("system", f"{message.content}\n\n{JSON_ONLY_INSTRUCTION}")
            return [*messages[:index], updated, *messages[index + 1 :]]
    return [ChatMessage("system", JSON_ONLY_INSTRUCTION), *messages]
