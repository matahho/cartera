from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class UnitChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolio.Portfolio',
        verbose_name=_('Portfolio'),
        related_name='unit_changes',
        on_delete=models.CASCADE,
    )
    volume_change = models.IntegerField(
        _('Volume Change'),
    )
    time_of_change = models.DateTimeField(
        _('Time of Change'),
    )
