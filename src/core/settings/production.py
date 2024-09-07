from core.s3_storage import DDNFilesStorage
from .base import *

DEBUG = False

DEFAULT_FILE_STORAGE = environ.get('DEFAULT_FILE_STORAGE', '')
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

STATICFILES_STORAGE = environ.get(
    'STATICFILES_STORAGE', 'django.contrib.staticfiles.storage.StaticFilesStorage'
)

DDN_STORAGE_ENDPOINT_URL = environ.get('DDN_STORAGE_ENDPOINT_URL')
DDN_SECRET_ACCESS_KEY = environ.get('DDN_SECRET_ACCESS_KEY')
DDN_ACCESS_KEY_ID = environ.get('DDN_ACCESS_KEY')
DDN_STORAGE_BUCKET_NAME = environ.get('DDN_STORAGE_BUCKET_NAME')
DDN_FILES_LOCATION = environ.get('DDN_FILES_LOCATION', 'ddn')
DDN_STORAGE = DDNFilesStorage
