"""Redis caching service."""
import json
import time
from typing import Optional, Any
from redis.asyncio import Redis
from app.config import get_settings

settings = get_settings()


class RedisService:
    """Redis connection and caching operations."""

    def __init__(self):
        self.redis: Optional[Redis] = None

    async def connect(self) -> None:
        """Establish Redis connection."""
        self.redis = Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            password=settings.REDIS_PASSWORD,
            decode_responses=True,
            socket_connect_timeout=5,
        )

    async def disconnect(self) -> None:
        """Close Redis connection."""
        if self.redis:
            await self.redis.close()

    async def get(self, key: str) -> Optional[Any]:
        """Get value from cache."""
        if not self.redis:
            return None
        try:
            value = await self.redis.get(key)
            if value:
                return json.loads(value)
            return None
        except Exception:
            return None

    async def set(
        self, key: str, value: Any, expire_seconds: int = 300
    ) -> bool:
        """Set value in cache with expiration."""
        if not self.redis:
            return False
        try:
            serialized = json.dumps(value)
            await self.redis.setex(key, expire_seconds, serialized)
            return True
        except Exception:
            return False

    async def delete(self, key: str) -> bool:
        """Delete key from cache."""
        if not self.redis:
            return False
        try:
            await self.redis.delete(key)
            return True
        except Exception:
            return False

    async def check_health(self) -> tuple[bool, float, dict]:
        """
        Check Redis health.

        Returns:
            tuple: (is_healthy, latency_ms, details)
        """
        start = time.time()
        try:
            if not self.redis:
                await self.connect()
            await self.redis.ping()
            latency = (time.time() - start) * 1000
            info = await self.redis.info("server")
            return True, latency, {"redis_version": info.get("redis_version")}
        except Exception as e:
            latency = (time.time() - start) * 1000
            return False, latency, {"error": str(e)}


# Global Redis service instance
redis_service = RedisService()


async def get_redis() -> RedisService:
    """Dependency for getting Redis service."""
    return redis_service
