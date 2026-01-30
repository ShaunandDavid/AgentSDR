# worker-service/app/redis_client.py
import redis
from . import settings

def get_redis():
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
