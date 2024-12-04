from django.conf import settings
from redis import Redis

REDIS_CONF = {
    'host': settings.REDIS_DB_HOST,
    'port': settings.REDIS_DB_PORT,
    'db': settings.REDIS_DB_DB_NUMBER,
    'password': settings.REDIS_DB_PASSWORD,
}

redis_db = Redis(**REDIS_CONF)

PRICE_REDIS_CONF = {
    'host': settings.REDIS_DB_HOST,
    'port': settings.REDIS_DB_PORT,
    'db': settings.PRICE_REDIS_DB_DB_NUMBER,
    'password': settings.REDIS_DB_PASSWORD,
}

price_redis_db = Redis(**PRICE_REDIS_CONF)
