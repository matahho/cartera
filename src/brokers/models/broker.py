from model_utils.models import TimeStampedModel
from django.db import models
import uuid


class BrokerOMSChoice(models.TextChoices):
    SAHRA = 'Sahra'


class Broker(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True, null=True, blank=True)
    proposed_name = models.CharField(max_length=255, null=True, blank=True)
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, db_index=True, unique=True
    )
    csd_code = models.CharField(max_length=255, null=False, blank=False, unique=True)

    oms = models.CharField(
        choices=BrokerOMSChoice.choices,
        max_length=50,
        null=True,
        blank=True,
    )

    def __str__(self):
        return f'{self.name}'
