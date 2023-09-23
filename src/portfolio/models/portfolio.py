import uuid

from django.db import models
from model_utils.models import TimeStampedModel

from accounts.models import User


class Portfolio(TimeStampedModel):
    DEFAULT_NAV = 10_000

    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=256)
    portfolio_manager = models.ForeignKey(
        User, on_delete=models.PROTECT, related_name='portfolios', to_field='enigma_id'
    )

    def __str__(self):
        return self.name

    class Meta:
        ordering = [
            '-created',
        ]
