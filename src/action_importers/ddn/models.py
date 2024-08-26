from django.db import models
from model_utils.models import TimeStampedModel, UUIDModel

from core.s3_storage import DDNFilesStorage


class DDNImportStatusChoices(models.TextChoices):
    PENDING = ('pending', 'Pending')
    PROCESSING = ('processing', 'Processing')
    SUCCESS = ('success', 'Success')
    FAIL = ('fail', 'Fail')


class DDNImportRequest(TimeStampedModel, UUIDModel):
    def get_upload_to(self, filename):
        return f'{self.portfolio.uuid}/{filename}'

    portfolio = models.ForeignKey('portfolios.Portfolio', on_delete=models.CASCADE)
    import_file = models.FileField(upload_to=get_upload_to, storage=DDNFilesStorage)
    status = models.CharField(max_length=20, choices=DDNImportStatusChoices.choices)
    error_message = models.TextField(null=True, blank=True)
