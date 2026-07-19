"""Redis-backed cache used for shared authentication and ETF state."""

import json
from typing import Any

from redis import Redis
from redis.exceptions import RedisError

from backend.app.core.settings import settings


class CacheUnavailableError(RuntimeError):
    pass


class RedisCache:
    def __init__(self, client: Redis | None = None):
        self.client = client or Redis.from_url(
            settings.redis_url, decode_responses=True
        )

    def set(
        self, key: str, value: Any, expire: int | None = None, ttl: Any = None
    ) -> None:
        if ttl is not None and expire is None:
            expire = (
                int(ttl.total_seconds()) if hasattr(ttl, "total_seconds") else int(ttl)
            )
        try:
            self.client.set(key, json.dumps(value), ex=expire)
        except RedisError as exc:
            raise CacheUnavailableError("Redis is unavailable") from exc

    def get(self, key: str) -> Any:
        try:
            value = self.client.get(key)
        except RedisError as exc:
            raise CacheUnavailableError("Redis is unavailable") from exc
        if value is None:
            return None
        try:
            return json.loads(value)
        except (TypeError, json.JSONDecodeError):
            return value

    def delete(self, key: str) -> None:
        try:
            self.client.delete(key)
        except RedisError as exc:
            raise CacheUnavailableError("Redis is unavailable") from exc

    def ping(self) -> bool:
        try:
            return bool(self.client.ping())
        except RedisError:
            return False


cache = RedisCache()
