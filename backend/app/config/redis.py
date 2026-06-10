import redis.asyncio as redis

from app.config.settings import settings


redis_client = None

if settings.redis_enabled:
    redis_client = redis.from_url(
        settings.redis_url,
        decode_responses=True,
    )


async def close_redis():
    if redis_client:
        await redis_client.aclose()
