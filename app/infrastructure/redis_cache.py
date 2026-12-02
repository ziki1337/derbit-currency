import json
import logging
from datetime import datetime, timezone
from typing import Any, Optional

import redis.asyncio as redis

from app.core.cache import CacheBackend

logger = logging.getLogger(__name__)


class RedisCache(CacheBackend):
    def __init__(self, redis_url: str, ttl: int = 120):
        self._redis = redis.from_url(redis_url, decode_responses=True)
        self._ttl = ttl

    async def get(self, key: str) -> Optional[Any]:
        raw = await self._redis.get(key)
        if not raw:
            return None
        try:
            payload = json.loads(raw)
            fetched_at = datetime.fromisoformat(payload["fetched_at"])
            now = datetime.now(timezone.utc)
            if fetched_at.replace(second=0, microsecond=0) < now.replace(second=0, microsecond=0):
                await self.delete(key)
                return None
            return payload["data"]
        except (json.JSONDecodeError, KeyError, ValueError):
            await self.delete(key)
            return None

    async def set(self, key: str, value: Any, ttl: int | None = None) -> None:
        payload = {
            "data": value,
            "fetched_at": datetime.now(timezone.utc).isoformat(),
        }
        await self._redis.set(key, json.dumps(payload), ex=ttl or self._ttl)

    async def delete(self, key: str) -> None:
        await self._redis.delete(key)

    async def close(self) -> None:
        await self._redis.close()

