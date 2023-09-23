from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class ReceivableChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolio.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='receivable_changes',
    )
    total_value_change = models.FloatField(
        _('Total Value'),
    )
    time_of_change = models.DateTimeField(
        _('Time of Change'),
    )

    class Meta:
        ordering = [
            'time_of_change',
        ]
