# ingest-service/app/redisq.py
import redis
from . import settings

def get_redis():
    return redis.Redis.from_url(settings.REDIS_URL, decode_responses=True)
