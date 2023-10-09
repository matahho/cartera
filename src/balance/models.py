from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction


class BalanceChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolio.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='balance_changes',
    )
    action = models.ForeignKey(
        to=BaseAction,
        verbose_name=_('Action'),
        on_delete=models.CASCADE,
        related_name='balance_changes',
        editable=False,
        null=True,
    )
    change_amount = models.FloatField(
        _('Amount'),
    )
    datetime = models.DateTimeField(
        _('Datetime'),
    )

    class Meta:
        ordering = [
            'datetime',
        ]
