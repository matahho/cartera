from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class BalanceChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolio.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='balance_changes',
    )
    change_amount = models.FloatField(
        _('Amount'),
    )
    time_of_change = models.DateTimeField(
        _('Time of Change'),
    )

    class Meta:
        ordering = [
            'time_of_change',
        ]
