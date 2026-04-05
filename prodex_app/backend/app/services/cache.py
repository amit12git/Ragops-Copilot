from __future__ import annotations

import json
import redis
from app.config import settings


class RedisCache:
    def __init__(self) -> None:
        self.client = redis.from_url(settings.redis_url, decode_responses=True)

    def set_json(self, key: str, value: dict, ttl_seconds: int = 3600) -> None:
        self.client.set(key, json.dumps(value), ex=ttl_seconds)

    def get_json(self, key: str) -> dict | None:
        raw = self.client.get(key)
        if not raw:
            return None
        return json.loads(raw)
