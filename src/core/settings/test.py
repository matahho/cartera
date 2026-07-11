from .base import *  # noqa
import sys

REST_FRAMEWORK.update(
    {
        'DEFAULT_AUTHENTICATION_CLASSES': ('accounts.auth.CarteraJWTLocalAuth',),
        'PAGE_SIZE': 30,
    }
)

IS_TEST_ENVIRONMENT = True

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

STATICFILES_LOCATION = 'static'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
DEBUG = False
REDIS_SENTINEL_ENABLED = False
