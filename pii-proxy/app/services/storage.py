import json
import os
from typing import Dict, Optional

from redis.asyncio import Redis


class RedisManager:
    def __init__(self):
        self.redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
        self.redis = Redis.from_url(self.redis_url)

    async def set_mapping(self, request_id: str, mapping: Dict, ttl: int = 600) -> None:
        """Store a mapping in Redis with the given TTL."""
        await self.redis.setex(request_id, ttl, json.dumps(mapping))

    async def get_mapping(self, request_id: str) -> Optional[Dict]:
        """Retrieve a mapping from Redis by request_id."""
        data = await self.redis.get(request_id)
        if data:
            return json.loads(data)
        return None