from django.conf import settings
from redis import Redis
from redis.sentinel import Sentinel


def create_redis_client():
    common_options = {
        'db': int(settings.REDIS_DB_DB_NUMBER),
        'password': settings.REDIS_DB_PASSWORD,
        'socket_connect_timeout': 2,
        'socket_timeout': 2,
        'health_check_interval': 30,
    }

    if settings.REDIS_SENTINEL_ENABLED:
        sentinel = Sentinel(
            [
                (
                    settings.REDIS_DB_HOST,
                    int(settings.REDIS_DB_SENTINEL_PORT),
                )
            ],
            socket_connect_timeout=2,
            socket_timeout=2,
            sentinel_kwargs={
                'password': settings.REDIS_DB_PASSWORD,
            },
        )

        return sentinel.master_for(
            settings.REDIS_SENTINEL_MASTER_NAME,
            **common_options,
        )

    return Redis(
        host=settings.REDIS_DB_HOST,
        port=int(settings.REDIS_DB_PORT),
        **common_options,
    )


redis_db = create_redis_client()
