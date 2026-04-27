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
    from django.core.files.storage import FileSystemStorage

    storage_map = {
        'ImporterFilesStorage': ImporterFilesStorage,
        'FileSystemStorage': FileSystemStorage,
    }
    return storage_map.get(settings.IMPORTER_STORAGE, InMemoryStorage)()


def replace_half_space_with(target_char: str, symbol: str):
    return symbol.replace('\u200c', target_char).replace('\u200f', target_char)
