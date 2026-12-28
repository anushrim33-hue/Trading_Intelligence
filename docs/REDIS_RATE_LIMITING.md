# Redis Rate Limiting
- Start Redis locally (loopback-only, password required): `docker compose -f docker-compose.redis.yml up -d`.
- Set `REDIS_URL=redis://:<password>@127.0.0.1:6379/0` and `RATE_LIMIT_FAIL_CLOSED=true`.
- Responses exceeding limits return `429 Too Many Requests` with `Retry-After`.
- **Current Environment Status:** `redis` Python client is installed and `RedisRateLimiter` is unit-tested with an in-process fake Redis; **no live `redis-server` or Docker daemon is available here**, so live Redis container tests are **NOT RUN / BLOCKED**.
