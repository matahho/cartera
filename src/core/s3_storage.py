from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage


class BaseStorage(S3Boto3Storage):
    default_acl = 'public-read'


class StaticStorage(BaseStorage):
    location = settings.STATICFILES_LOCATION
    querystring_auth = False
