import uuid
from django.core.validators import FileExtensionValidator
from django.db import models, transaction
from model_utils.models import TimeStampedModel
from action_importers.utils import ImportStatusChoices
from action_importers.utils import get_storage


class BrokerTradeImportRequest(TimeStampedModel):
    def get_upload_to(self, filename):
        return f'brokers-trade/{self.portfolio.uuid}/{filename}'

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
    warning_message = models.TextField(null=True, blank=True)
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, db_index=True, unique=True
    )
    apply_capital_raise = models.BooleanField(
        verbose_name='Create Corresponding Capital Raises'
    )
    apply_dps = models.BooleanField(verbose_name='Create Corresponding DPS')

    broker = models.ForeignKey('brokers.Broker', on_delete=models.PROTECT)

    def save(self, *args, **kwargs):
        from action_importers.brokers_importers.tasks import (
            execute_import_broker_trade_request_task,
        )

        creating = False
        if not self.id:
            creating = True
        self.full_clean()
        super().save(*args, **kwargs)
        if creating:
            transaction.on_commit(
                lambda: execute_import_broker_trade_request_task.delay(self.id)
            )

    class Meta:
        ordering = ('-created',)
