"""In-memory rate limits (api-conventions.md, Section 7).

Counts are kept per process, which is enough for the single backend instance of the MVP.

How to use the limits:
- per IP address: `dependencies=[Depends(limit_per_ip(AUTH_PER_IP))]` on the route;
- per user: `Depends(limit_per_user(AI_PER_USER))` from `shared/auth.py` (every signed-in request
  is also counted against `DEFAULT_PER_USER` by `get_current_user`);
- per conversation: `Depends(limit_per_conversation(PUBLIC_CHAT_PER_CONVERSATION))` on routes
  with a `conversationId` path parameter.
"""

import math
import threading
import time
from collections import defaultdict, deque
from collections.abc import Callable
from dataclasses import dataclass

from fastapi import Request

from app.shared.errors import AppError


@dataclass(frozen=True)
class RateRule:
    name: str
    limit: int
    window_seconds: int = 60


AUTH_PER_IP = RateRule("auth-per-ip", 10)
AI_PER_USER = RateRule("ai-per-user", 20)
PUBLIC_CHAT_PER_CONVERSATION = RateRule("public-chat-per-conversation", 10)
PUBLIC_CHAT_PER_IP = RateRule("public-chat-per-ip", 30)
DEFAULT_PER_USER = RateRule("default-per-user", 300)


class RateLimiter:
    """Sliding-window counter: at most `rule.limit` hits per key within `rule.window_seconds`."""

    def __init__(self, clock: Callable[[], float] = time.monotonic) -> None:
        self._clock = clock
        self._hits: defaultdict[tuple[str, str], deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def hit(self, rule: RateRule, key: str) -> None:
        """Count one request for `key`; raise RATE_LIMITED when the limit is already reached."""
        now = self._clock()
        with self._lock:
            hits = self._hits[(rule.name, key)]
            while hits and hits[0] <= now - rule.window_seconds:
                hits.popleft()
            if len(hits) >= rule.limit:
                retry_after = math.ceil(hits[0] + rule.window_seconds - now)
                raise AppError("RATE_LIMITED", headers={"Retry-After": str(max(retry_after, 1))})
            hits.append(now)

    def reset(self) -> None:
        with self._lock:
            self._hits.clear()


rate_limiter = RateLimiter()


def client_ip(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def limit_per_ip(rule: RateRule) -> Callable[[Request], None]:
    def dependency(request: Request) -> None:
        rate_limiter.hit(rule, client_ip(request))

    return dependency


def limit_per_conversation(rule: RateRule) -> Callable[[Request], None]:
    def dependency(request: Request) -> None:
        rate_limiter.hit(rule, str(request.path_params.get("conversationId", "")))

    return dependency
