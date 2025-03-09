from django.conf import settings
from django.core.files.storage import InMemoryStorage
from django.db import models


class ImportStatusChoices(models.TextChoices):
    PENDING = ('pending', 'Pending')
    PROCESSING = ('processing', 'Processing')
    SUCCESS = ('success', 'Success')
    FAIL = ('fail', 'Fail')


def get_storage():
    from core.s3_storage import ImporterFilesStorage

    storage_map = {'ImporterFilesStorage': ImporterFilesStorage}
    return storage_map.get(settings.IMPORTER_STORAGE, InMemoryStorage)()
