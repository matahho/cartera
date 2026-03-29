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


LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'json': {
            '()': 'pythonjsonlogger.jsonlogger.JsonFormatter',
            'fmt': '%(asctime)s %(levelname)s %(name)s %(message)s',
            'datefmt': '%Y-%m-%dT%H:%M:%S.%fZ',
            'json_ensure_ascii': False,
        },
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
        'simple': {
            'format': '{levelname} {message}',
            'style': '{',
        },
    },
    'filters': {
        'require_debug_true': {
            '()': 'django.utils.log.RequireDebugTrue',
        },
        'require_debug_false': {
            '()': 'django.utils.log.RequireDebugFalse',
        },
    },
    'handlers': {
        'stdout': {
            'class': 'logging.StreamHandler',
            'stream': sys.stdout,
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'api_logger': {
            'handlers': ['stdout'],
            'level': 'INFO',
            'propagate': False,
        },
        'django': {
            'handlers': [
                'stdout',
            ],
            'propagate': True,
        },
        'django.request': {
            'handlers': ['stdout'],
            'level': 'ERROR',
            'propagate': True,
        },
        'django.server': {
            'handlers': ['stdout'],
            'level': 'ERROR',
            'propagate': True,
        },
    },
}


MEDIA_ROOT = os.path.join(path.dirname(BASE_DIR), 'media')
MEDIA_URL = '/media/'

IMPORTER_STORAGE = 'FileSystemStorage'
IMPORTER_FILES_LOCATION = os.path.join(MEDIA_ROOT, 'ddn')

IMPORTER_STORAGE_ENDPOINT_URL = None
IMPORTER_SECRET_ACCESS_KEY = None
IMPORTER_ACCESS_KEY_ID = None
IMPORTER_STORAGE_BUCKET_NAME = None

STATICFILES_LOCATION = 'static'
