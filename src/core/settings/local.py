from .base import *

DEBUG = True
if DEBUG:
    INSTALLED_APPS += [
        # Dev extensions
        'django_extensions',
        'debug_toolbar',
    ]

    MIDDLEWARE += [
        'debug_toolbar.middleware.DebugToolbarMiddleware',
    ]
