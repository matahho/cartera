from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction


class ReceivableTypeChoice(models.TextChoices):
    dps = ('dps', _('DPS'))
    sold_stock_right = ('sold_stock_right', _('Sold Stock Right'))


class ReceivableChange(TimeStampedModel):
    type = models.CharField(
        _('Type'), max_length=20, choices=ReceivableTypeChoice.choices, null=True
    )
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='receivable_changes',
    )
    action = models.ForeignKey(
        to=BaseAction,
        verbose_name=_('Action'),
        on_delete=models.CASCADE,
        related_name='receivable_changes',
        editable=False,
    )
    total_value_change = models.FloatField(
        _('Total Value'),
    )
    datetime = models.DateTimeField(
        _('Time of Change'),
    )

    class Meta:
        ordering = [
            'datetime',
        ]
