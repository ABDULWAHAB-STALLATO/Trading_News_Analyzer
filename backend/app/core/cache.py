import logging
import time
from app.core.config import settings

logger = logging.getLogger(__name__)

redis_client = None
_redis_available = False
_last_retry_time = 0
_RETRY_COOLDOWN = 60

try:
    import redis.asyncio as aioredis
    redis_client = aioredis.from_url(
        settings.REDIS_URL,
        decode_responses=True,
        socket_connect_timeout=3,
        socket_timeout=3,
    )
    _redis_available = True
except Exception as e:
    logger.warning(f"Redis async client init failed: {e}. Running without cache.")


def _can_retry() -> bool:
    global _last_retry_time
    now = time.time()
    if now - _last_retry_time >= _RETRY_COOLDOWN:
        _last_retry_time = now
        return True
    return False


async def cache_set(key: str, value: str, ttl: int = 300):
    global _redis_available
    if not _redis_available or redis_client is None:
        if _can_retry():
            try:
                await redis_client.ping()
                _redis_available = True
                logger.info("Redis reconnected successfully")
            except Exception:
                pass
        if not _redis_available:
            return
    try:
        await redis_client.setex(key, ttl, value)
    except Exception as e:
        logger.warning(f"cache_set failed: {e}")
        _redis_available = False


async def cache_get(key: str):
    global _redis_available
    if not _redis_available or redis_client is None:
        if _can_retry():
            try:
                await redis_client.ping()
                _redis_available = True
                logger.info("Redis reconnected successfully")
            except Exception:
                pass
        if not _redis_available:
            return None
    try:
        return await redis_client.get(key)
    except Exception as e:
        logger.warning(f"cache_get failed: {e}")
        _redis_available = False
        return None


async def cache_delete(key: str):
    if not _redis_available or redis_client is None:
        return
    try:
        await redis_client.delete(key)
    except Exception:
        pass
