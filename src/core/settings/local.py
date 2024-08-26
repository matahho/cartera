import sys

from .base import *

REST_FRAMEWORK.update(
    {
        'DEFAULT_AUTHENTICATION_CLASSES': (
            'accounts.auth.CarteraSessionAuthentication',
            'accounts.auth.CarteraJWTLocalAuth',
        ),
    }
)

DEBUG = True
if DEBUG:
    INSTALLED_APPS += [
        # Dev extensions
        'debug_toolbar',
    ]

    MIDDLEWARE += [
        'debug_toolbar.middleware.DebugToolbarMiddleware',
    ]

if '--notebook' in sys.argv:
    import os

    # When code is in running under the Jupyter environment ignore the database sync to async requirement
    os.environ['DJANGO_ALLOW_ASYNC_UNSAFE'] = 'true'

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
DDN_FILES_LOCATION = 'ddn'

DDN_STORAGE_ENDPOINT_URL = ''
DDN_SECRET_ACCESS_KEY = ''
DDN_ACCESS_KEY_ID = ''
DDN_S3_CUSTOM_DOMAIN = ''
DDN_STORAGE_BUCKET_NAME = ''
DDN_FILES_LOCATION = ''
