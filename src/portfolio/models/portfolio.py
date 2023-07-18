import uuid
from compositefk.fields import CompositeForeignKey

from django.db import models
from model_utils.models import TimeStampedModel

from accounts.models import User


class Portfolio(TimeStampedModel):
    DEFAULT_NAV = 10000

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=256)
    balance = models.FloatField(default=0)
    user_id = models.IntegerField()
    user = CompositeForeignKey(
        User,
        on_delete=models.PROTECT,
        related_name='portfolios',
        to_fields={'id': 'user_id'}
    )
    units = models.FloatField(default=0)

    def __str__(self):
        return self.name
