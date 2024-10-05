import uuid

from django.conf import settings
from django.core.files.storage import InMemoryStorage
from django.core.validators import FileExtensionValidator
from django.db import models, transaction
from model_utils.models import TimeStampedModel


class DDNImportStatusChoices(models.TextChoices):
    PENDING = ('pending', 'Pending')
    PROCESSING = ('processing', 'Processing')
    SUCCESS = ('success', 'Success')
    FAIL = ('fail', 'Fail')


def get_storage():
    from core.s3_storage import ImporterFilesStorage

    storage_map = {'ImporterFilesStorage': ImporterFilesStorage}
    return storage_map.get(settings.IMPORTER_STORAGE, InMemoryStorage)()


class DDNImportRequest(TimeStampedModel):
    def get_upload_to(self, filename):
        return f'ddn/{self.portfolio.uuid}/{filename}'

    portfolio = models.ForeignKey('portfolios.Portfolio', on_delete=models.CASCADE)
    import_file = models.FileField(
        upload_to=get_upload_to,
        storage=get_storage,
        validators=[FileExtensionValidator(allowed_extensions=['xlsx'])],
    )
    status = models.CharField(
        max_length=20,
        choices=DDNImportStatusChoices.choices,
        default=DDNImportStatusChoices.PENDING,
    )
    error_message = models.TextField(null=True, blank=True)
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, db_index=True, unique=True
    )
    apply_capital_raise = models.BooleanField(
        verbose_name='Create Corresponding Capital Raises'
    )
    apply_dps = models.BooleanField(verbose_name='Create Corresponding DPS')

    def save(self, *args, **kwargs):
        from action_importers.ddn.tasks import execute_import_ddn_request_task

        creating = False
        if not self.id:
            creating = True
        self.full_clean()
        super().save(*args, **kwargs)
        if creating:
            transaction.on_commit(
                lambda: execute_import_ddn_request_task.delay(self.id)
            )

    class Meta:
        ordering = ('-created',)


class SecuritySymbolAlias(models.Model):
    text_to_replace = models.CharField(max_length=255, unique=True)
    replaced_text = models.CharField(max_length=255)

    class Meta:
        verbose_name_plural = 'Security Symbol Aliases'
