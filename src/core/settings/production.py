import sys

from django.core.exceptions import ImproperlyConfigured

from .base import *

DEBUG = False

REQUIRED_ENV_SETTINGS = {
    'ENIGMA_SECURITY_CORE_BASE_URL': ENIGMA_SECURITY_CORE_BASE_URL,
    'ENIGMA_AUTH_SERVICE_BASE_URL': ENIGMA_AUTH_SERVICE_BASE_URL,
}

MISSING_ENIGMA_ENV_SETTINGS = [
    setting_name
    for setting_name, setting_value in REQUIRED_ENV_SETTINGS.items()
    if not setting_value
]

if MISSING_ENIGMA_ENV_SETTINGS:
    raise ImproperlyConfigured(
        'Missing required production settings environment: %s'
        % ', '.join(MISSING_ENIGMA_ENV_SETTINGS)
    )

AWS_S3_CUSTOM_DOMAIN = environ.get('AWS_S3_CUSTOM_DOMAIN', '')

AWS_ACCESS_KEY_ID = environ.get('AWS_ACCESS_KEY_ID', '')
AWS_SECRET_ACCESS_KEY = environ.get('AWS_SECRET_ACCESS_KEY', '')
AWS_S3_ENDPOINT_URL = environ.get('STORAGE_ENDPOINT_URL', '')
AWS_STORAGE_BUCKET_NAME = environ.get('STORAGE_BUCKET_NAME', '')

AWS_AWS_OBJECT_PARAMETERS = {
    'CacheControl': 'max-age=86400',
}

STATICFILES_LOCATION = 'static'

STATIC_URL = '%s/%s/' % (AWS_S3_CUSTOM_DOMAIN, STATICFILES_LOCATION)

STORAGES['staticfiles'] = {
    'BACKEND': environ.get(
        'STATICFILES_STORAGE', 'django.contrib.staticfiles.storage.StaticFilesStorage'
    ),
}

IMPORTER_STORAGE = 'ImporterFilesStorage'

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
            'formatter': 'json',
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
SENTRY_DSN = environ.get('SENTRY_DSN')
SENTRY_ENVIRONMENT_NAME = environ.get('SENTRY_ENVIRONMENT_NAME', 'develop')
if SENTRY_DSN:
    import sentry_sdk
    from sentry_sdk.integrations.django import DjangoIntegration

    sentry_sdk.integrations.logging.ignore_logger('api_logger')

    sentry_sdk.init(
        dsn=SENTRY_DSN,
        integrations=[DjangoIntegration()],
        environment=SENTRY_ENVIRONMENT_NAME,
        send_default_pii=True,
    )
