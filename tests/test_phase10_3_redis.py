"""Phase 10.3 Redis shared rate limiter tests (fake in-process Redis + outage policies)."""

from __future__ import annotations

from app.core.rate_limit import RedisRateLimiter


class _FakePipeline:
    def __init__(self, store: dict[str, int]) -> None:
        self.store = store
        self.ops: list[tuple[str, str, int]] = []

    def incr(self, key: str, amount: int = 1):
        self.ops.append(("incr", key, amount))
        return self

    def expire(self, key: str, ttl: int):
        self.ops.append(("expire", key, ttl))
        return self

    def execute(self):
        out = []
        for op, key, val in self.ops:
            if op == "incr":
                self.store[key] = self.store.get(key, 0) + val
                out.append(self.store[key])
            else:
                out.append(True)
        return out


class _FakeRedis:
    def __init__(self) -> None:
        self.store: dict[str, int] = {}

    def pipeline(self):
        return _FakePipeline(self.store)

    def ping(self) -> bool:
        return True


class _DownRedis:
    def pipeline(self):
        raise ConnectionError("Redis unreachable")

    def ping(self) -> bool:
        raise ConnectionError("Redis unreachable")


def test_redis_rate_limiter_shared_across_instances() -> None:
    shared_redis = _FakeRedis()
    limiter_a = RedisRateLimiter(shared_redis, max_requests=3, window_seconds=60)
    limiter_b = RedisRateLimiter(shared_redis, max_requests=3, window_seconds=60)

    assert limiter_a.check("ip1:/login")[0] is True
    assert limiter_b.check("ip1:/login")[0] is True
    assert limiter_a.check("ip1:/login")[0] is True
    allowed, retry_after = limiter_b.check("ip1:/login")
    assert allowed is False
    assert retry_after >= 1


def test_redis_outage_fail_closed_vs_fail_open() -> None:
    closed = RedisRateLimiter(_DownRedis(), max_requests=5, fail_closed=True)
    allowed, retry_after = closed.check("ip1:/login")
    assert allowed is False
    assert retry_after == 60
    assert closed.ping()[0] is False

    opened = RedisRateLimiter(_DownRedis(), max_requests=5, fail_closed=False)
    assert opened.check("ip1:/login")[0] is True
