import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient

from app.shared.errors import AppError, register_error_handlers
from app.shared.rate_limit import (
    AI_PER_USER,
    AUTH_PER_IP,
    DEFAULT_PER_USER,
    PUBLIC_CHAT_PER_CONVERSATION,
    PUBLIC_CHAT_PER_IP,
    RateLimiter,
    RateRule,
    limit_per_conversation,
    limit_per_ip,
)


class FakeClock:
    def __init__(self) -> None:
        self.now = 1000.0

    def __call__(self) -> float:
        return self.now


def test_limits_match_api_conventions() -> None:
    assert (AUTH_PER_IP.limit, AUTH_PER_IP.window_seconds) == (10, 60)
    assert (AI_PER_USER.limit, AI_PER_USER.window_seconds) == (20, 60)
    assert PUBLIC_CHAT_PER_CONVERSATION.limit == 10
    assert PUBLIC_CHAT_PER_IP.limit == 30
    assert DEFAULT_PER_USER.limit == 300


def test_blocks_the_request_after_the_limit_and_reports_retry_after() -> None:
    clock = FakeClock()
    limiter = RateLimiter(clock)
    rule = RateRule("test", limit=3, window_seconds=60)
    for _ in range(3):
        limiter.hit(rule, "1.2.3.4")

    clock.now += 15
    with pytest.raises(AppError) as error:
        limiter.hit(rule, "1.2.3.4")

    assert error.value.code == "RATE_LIMITED"
    assert error.value.status == 429
    assert error.value.headers == {"Retry-After": "45"}


def test_window_slides_and_keys_are_independent() -> None:
    clock = FakeClock()
    limiter = RateLimiter(clock)
    rule = RateRule("test", limit=1, window_seconds=60)
    limiter.hit(rule, "a")
    limiter.hit(rule, "b")

    clock.now += 60
    limiter.hit(rule, "a")


def test_rules_with_the_same_key_are_counted_separately() -> None:
    limiter = RateLimiter(FakeClock())
    limiter.hit(RateRule("one", limit=1), "user")
    limiter.hit(RateRule("two", limit=1), "user")


def test_ip_dependency_returns_429_on_the_eleventh_auth_request() -> None:
    app = FastAPI()
    register_error_handlers(app)

    @app.post("/login", dependencies=[Depends(limit_per_ip(AUTH_PER_IP))])
    def login() -> None:
        return None

    client = TestClient(app)
    statuses = [client.post("/login").status_code for _ in range(11)]

    assert statuses == [200] * 10 + [429]
    assert client.post("/login").json()["error"]["code"] == "RATE_LIMITED"


def test_conversation_dependency_counts_per_conversation() -> None:
    app = FastAPI()
    register_error_handlers(app)
    limit = Depends(limit_per_conversation(PUBLIC_CHAT_PER_CONVERSATION))

    @app.post("/conversations/{conversationId}/messages", dependencies=[limit])
    def send(conversationId: str) -> None:  # noqa: N803  # path name from the contract
        return None

    client = TestClient(app)
    first = [client.post("/conversations/c1/messages").status_code for _ in range(11)]
    other = client.post("/conversations/c2/messages").status_code

    assert first[-1] == 429
    assert other == 200
