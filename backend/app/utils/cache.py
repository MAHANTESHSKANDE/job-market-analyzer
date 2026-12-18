import redis
from app.config import settings
redis_client = redis.from_url(
    settings.REDIS_URL,
    decode_responses=True,
    protocol=2,
    socket_connect_timeout=5,
    socket_timeout=5
)
def get_cache(key: str):
    return redis_client.get(key)
def set_cache(key: str, value: str, expiry: int = 300):
    return redis_client.setex(key, expiry, value)
def delete_cache(key: str):
    return redis_client.delete(key)
def check_redis():
    return redis_client.ping()
