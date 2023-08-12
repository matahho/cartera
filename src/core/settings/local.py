import sys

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

if '--notebook' in sys.argv:
    import os
    # When code is in running under the Jupyter environment ignore the database sync to async requirement
    os.environ['DJANGO_ALLOW_ASYNC_UNSAFE'] = 'true'
