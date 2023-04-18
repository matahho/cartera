from .base import *

DEBUG = True
if DEBUG:
    INSTALLED_APPS += [
        # Dev extensions
        'django_extensions',
    ]

ALLOWED_HOSTS = ['localhost']
