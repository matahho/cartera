import uuid
from compositefk.fields import CompositeForeignKey
from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _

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
        to_fields={'id': 'user_id'},
    )
    units = models.FloatField(default=0)

    def __str__(self):
        return self.name

    def change_balance(self, amount):
        self.balance += amount

        return self.balance

    def issuance_redemption_unit(self, units_to_change):
        self.units += units_to_change
        if self.units < 0:
            raise ValidationError(
                _(
                    'Units cannot have negative value, hint: you are redeeming too many units'
                )
            )

        return self.units
