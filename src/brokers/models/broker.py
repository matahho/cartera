from model_utils.models import TimeStampedModel
from django.db import models
import uuid


class Broker(TimeStampedModel):
    name = models.CharField(max_length=255, unique=True, null=False, blank=False)
    uuid = models.UUIDField(
        default=uuid.uuid4, editable=False, db_index=True, unique=True
    )
    csd_code = models.CharField(max_length=255, null=False, blank=False, unique=True)

    def __str__(self):
        return f'{self.name}'
