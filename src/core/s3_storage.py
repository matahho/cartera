from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage


class BaseStorage(S3Boto3Storage):
    default_acl = 'public-read'


class StaticStorage(BaseStorage):
    location = settings.STATICFILES_LOCATION
    querystring_auth = False


class DDNFilesStorage(BaseStorage):
    location = settings.DDN_FILES_LOCATION
    default_acl = 'private'
    querystring_auth = False

    def __init__(self, **kwargs):
        kwargs['endpoint_url'] = settings.DDN_STORAGE_ENDPOINT_URL
        kwargs['secret_key'] = settings.DDN_SECRET_ACCESS_KEY
        kwargs['access_key'] = settings.DDN_ACCESS_KEY_ID
        kwargs['custom_domain'] = settings.DDN_S3_CUSTOM_DOMAIN
        kwargs['bucket_name'] = settings.DDN_STORAGE_BUCKET_NAME
        kwargs['file_overwrite'] = False
        super().__init__(**kwargs)
