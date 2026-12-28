"""Shared rate limiting: Redis atomic backend with explicit fail-closed/open policy."""

from __future__ import annotations

import logging
import threading
import time
from collections import defaultdict, deque
from typing import Any

logger = logging.getLogger("tis.rate_limit")


class SlidingWindowRateLimiter:
    """Thread-safe in-memory per-key sliding-window rate limiter (development fallback only)."""

    def __init__(self, max_requests: int = 120, window_seconds: float = 60.0) -> None:
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self._hits: dict[str, deque[float]] = defaultdict(deque)
        self._lock = threading.Lock()

    def allow(self, key: str) -> bool:
        allowed, _retry = self.check(key)
        return allowed

    def check(self, key: str) -> tuple[bool, int]:
        now = time.monotonic()
        cutoff = now - self.window_seconds
        with self._lock:
            q = self._hits[key]
            while q and q[0] <= cutoff:
                q.popleft()
            if len(q) >= self.max_requests:
                retry_after = max(1, int(self.window_seconds - (now - q[0])))
                return False, retry_after
            q.append(now)
            return True, 0

    def ping(self) -> tuple[bool, str]:
        return True, "in_memory_dev_fallback"


class RedisRateLimiter:
    """Atomic shared rate limiter backed by Redis (safe across multiple API workers)."""

    def __init__(
        self,
        redis_client: Any,
        *,
        max_requests: int = 120,
        window_seconds: int = 60,
        fail_closed: bool = True,
        key_prefix: str = "tis:rl",
    ) -> None:
        self.client = redis_client
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.fail_closed = fail_closed
        self.key_prefix = key_prefix

    def allow(self, key: str) -> bool:
        allowed, _retry = self.check(key)
        return allowed

    def check(self, key: str) -> tuple[bool, int]:
        bucket = int(time.time() // self.window_seconds)
        redis_key = f"{self.key_prefix}:{key}:{bucket}"
        try:
            pipe = self.client.pipeline()
            pipe.incr(redis_key, 1)
            pipe.expire(redis_key, self.window_seconds + 2)
            count, _ = pipe.execute()
            if int(count) > self.max_requests:
                retry_after = max(1, self.window_seconds - int(time.time() % self.window_seconds))
                return False, retry_after
            return True, 0
        except Exception as exc:
            logger.warning("Redis rate limiter error (fail_closed=%s): %s", self.fail_closed, exc)
            if self.fail_closed:
                return False, self.window_seconds
            return True, 0

    def ping(self) -> tuple[bool, str]:
        try:
            self.client.ping()
            return True, "redis_connected"
        except Exception as exc:
            return False, f"redis_unavailable:{type(exc).__name__}"


def build_rate_limiter(
    *,
    redis_url: str | None,
    max_requests: int,
    window_seconds: int = 60,
    fail_closed: bool = True,
) -> RedisRateLimiter | SlidingWindowRateLimiter:
    """Instantiate RedisRateLimiter when ``redis_url`` is configured, else in-memory fallback."""
    if redis_url:
        import redis

        client = redis.Redis.from_url(redis_url, socket_connect_timeout=2, socket_timeout=2)
        return RedisRateLimiter(
            client,
            max_requests=max_requests,
            window_seconds=window_seconds,
            fail_closed=fail_closed,
        )
    return SlidingWindowRateLimiter(max_requests=max_requests, window_seconds=float(window_seconds))
