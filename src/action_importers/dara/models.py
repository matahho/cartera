import uuid
from django.core.validators import FileExtensionValidator
from django.db import models, transaction
from model_utils.models import TimeStampedModel
from action_importers.utils import ImportStatusChoices
from action_importers.utils import get_storage


class DaraImportRequest(TimeStampedModel):
    def get_upload_to(self, filename):
        return f'dara/{self.portfolio.uuid}/{filename}'

    portfolio = models.ForeignKey('portfolios.Portfolio', on_delete=models.CASCADE)
    import_file = models.FileField(
        upload_to=get_upload_to,
        storage=get_storage,
        validators=[FileExtensionValidator(allowed_extensions=['xlsx'])],
    )
    status = models.CharField(
        max_length=20,
        choices=ImportStatusChoices.choices,
        default=ImportStatusChoices.PENDING,
    )
    error_message = models.TextField(null=True, blank=True)
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, db_index=True, unique=True
    )
    issuance_nav_per_unit = models.PositiveIntegerField()
    apply_date = models.DateField()

    def save(self, *args, **kwargs):
        from action_importers.dara.tasks import execute_import_dara_request_task

        creating = False
        if not self.id:
            creating = True
        self.full_clean()
        super().save(*args, **kwargs)
        if creating:
            transaction.on_commit(
                lambda: execute_import_dara_request_task.delay(self.id)
            )

    class Meta:
        ordering = ('-created',)
