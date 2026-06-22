from django.db import models, transaction
from django.db.models import CheckConstraint, Q
from model_utils.models import TimeStampedModel
from django.utils.translation import gettext_lazy as _
import uuid

from commissions.exceptions import (
    CashbackOverlapError,
    CashbackInvalidDateIntervalError,
)
from portfolios.models import Portfolio


class Cashback(TimeStampedModel):
    uuid = models.UUIDField(
        default=uuid.uuid4,
        editable=False,
        unique=True,
    )
    portfolio = models.ForeignKey(to='portfolios.Portfolio', on_delete=models.CASCADE)
    start_date = models.DateField()

    end_date = models.DateField()

    cashback_rate = models.DecimalField(
        _('Broker Cashback Commission Rate'),
        max_digits=12,
        decimal_places=10,
    )

    broker = models.ForeignKey(to='brokers.Broker', on_delete=models.PROTECT)

    def check_overlap(self):
        qs = Cashback.objects.filter(
            broker=self.broker_id, portfolio=self.portfolio_id
        ).exclude(pk=self.pk)

        for cashback in qs:
            if min(cashback.end_date, self.end_date) >= max(
                cashback.start_date, self.start_date
            ):
                raise CashbackOverlapError

    def save(self, *args, **kwargs):
        if self.start_date >= self.end_date:
            raise CashbackInvalidDateIntervalError

        with transaction.atomic():
            Portfolio.objects.select_for_update().get(pk=self.portfolio.pk)
            self.check_overlap()
            super().save(*args, **kwargs)

    class Meta:
        constraints = [
            CheckConstraint(
                condition=Q(cashback_rate__gte=0) & Q(cashback_rate__lte=1),
                name='cashback_rate_range_constraint',
            )
        ]
