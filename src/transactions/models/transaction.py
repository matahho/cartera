import uuid

from django.db import models
from model_utils.models import TimeStampedModel

from portfolio.models import Portfolio


class Transaction(TimeStampedModel):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    date = models.DateField()
    portfolio = models.ForeignKey(
        Portfolio,
        on_delete=models.CASCADE,
    )

    @classmethod
    def from_db(cls, db, field_names, values):
        instance = super().from_db(db, field_names, values)

        # save old values, when model is loaded from database,
        # in a separate attribute on the model
        instance._old_values = dict(zip(field_names, values))

        return instance
