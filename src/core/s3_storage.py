from django.conf import settings
from storages.backends.s3boto3 import S3Boto3Storage


class BaseStorage(S3Boto3Storage):
    default_acl = 'public-read'


class StaticStorage(BaseStorage):
    location = settings.STATICFILES_LOCATION
    querystring_auth = False


class ImporterFilesStorage(BaseStorage):
    location = settings.IMPORTER_FILES_LOCATION
    default_acl = 'private'
    querystring_auth = True
    querystring_expire = 240  # seconds
    endpoint_url = settings.IMPORTER_STORAGE_ENDPOINT_URL
    secret_key = settings.IMPORTER_SECRET_ACCESS_KEY
    access_key = settings.IMPORTER_ACCESS_KEY_ID
    bucket_name = settings.IMPORTER_STORAGE_BUCKET_NAME
    custom_domain = None
    file_overwrite = False
