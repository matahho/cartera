from .base import *  # noqa

REST_FRAMEWORK.update(
    {
        'DEFAULT_AUTHENTICATION_CLASSES': ('accounts.auth.CarteraJWTLocalAuth',),
        'PAGE_SIZE': 30,
    }
)

IS_TEST_ENVIRONMENT = True

CELERY_TASK_ALWAYS_EAGER = True
CELERY_TASK_EAGER_PROPAGATES = True

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'appliers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'appliers': ['console'],
            'propagate': True,
        },
    },
}

STATICFILES_LOCATION = 'static'

LANGUAGE_CODE = 'en-us'
TIME_ZONE = 'UTC'
DEBUG = False
