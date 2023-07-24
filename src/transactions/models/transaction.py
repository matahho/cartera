import uuid

from django.db import models
from model_utils.models import TimeStampedModel


class Transaction(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
