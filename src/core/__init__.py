from .celery_config import app as celery_app
from .drf_spectacular import SimpleJWTTokenUserScheme

__all__ = [
    'celery_app',
]
