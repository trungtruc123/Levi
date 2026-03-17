import json

import redis.asyncio as redis


class CacheService:
    def __init__(self, redis_url: str) -> None:
        self._client = redis.from_url(redis_url, decode_responses=True)

    async def get(self, key: str) -> dict | None:
        cached = await self._client.get(key)
        return json.loads(cached) if cached else None

    async def set_success(self, key: str, payload: dict, ttl_seconds: int = 300) -> None:
        await self._client.setex(key, ttl_seconds, json.dumps(payload))
