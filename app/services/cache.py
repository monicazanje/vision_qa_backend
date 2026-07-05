import hashlib

import redis.asyncio as redis

from app.config import settings
from app.core.logging import logger


class Cache:
    """Redis wrapper for the frame-hash + question cache (§5.3) and the
    per-user rate-limit counter (§5.3 step 2).

    Every operation fails **open**: if Redis is unreachable, caching is simply
    skipped and rate limiting allows the request, so the API keeps working in a
    zero-setup local run.
    """

    def __init__(self, url: str) -> None:
        self._client = redis.from_url(url, decode_responses=True)

    @staticmethod
    def key(frame_hash: str, question: str) -> str:
        q = hashlib.sha256(question.strip().lower().encode()).hexdigest()[:16]
        return f"qa:{frame_hash}:{q}"

    async def get(self, key: str) -> str | None:
        try:
            return await self._client.get(key)
        except Exception as e:  # noqa: BLE001 - fail open
            logger.warning("Redis get failed (%s); skipping cache", e)
            return None

    async def set(self, key: str, value: str, ttl: int) -> None:
        try:
            await self._client.set(key, value, ex=ttl)
        except Exception as e:  # noqa: BLE001 - fail open
            logger.warning("Redis set failed (%s); skipping cache", e)

    async def allow(self, key: str, limit: int, window_seconds: int) -> bool:
        """Fixed-window per-user quota. Returns False when the limit is hit."""
        try:
            count = await self._client.incr(key)
            if count == 1:
                await self._client.expire(key, window_seconds)
            return count <= limit
        except Exception as e:  # noqa: BLE001 - fail open
            logger.warning("Redis rate-limit failed (%s); allowing", e)
            return True


_cache: Cache | None = None


def get_cache() -> Cache:
    global _cache
    if _cache is None:
        _cache = Cache(settings.redis_url)
    return _cache
