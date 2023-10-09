from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction


class ReceivableChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolio.Portfolio',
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
        null=True,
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
