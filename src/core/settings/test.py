from .base import *  # noqa

REST_FRAMEWORK.update(
    {
        'DEFAULT_AUTHENTICATION_CLASSES': ('accounts.auth.CarteraJWTLocalAuth',),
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
    'handlers': {
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console'],
            'propagate': True,
        },
    },
}

STATICFILES_LOCATION = 'static'

DDN_STORAGE_ENDPOINT_URL = ''
DDN_SECRET_ACCESS_KEY = ''
DDN_ACCESS_KEY_ID = ''
DDN_S3_CUSTOM_DOMAIN = ''
DDN_STORAGE_BUCKET_NAME = ''
DDN_FILES_LOCATION = ''
