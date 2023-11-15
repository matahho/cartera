from rest_framework_simplejwt.authentication import JWTStatelessUserAuthentication

from .base import *

DEBUG = True
if DEBUG:
    INSTALLED_APPS += [
        # Dev extensions
        'django_extensions',
    ]
