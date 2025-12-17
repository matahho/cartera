from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction


class UnitsChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        related_name='unit_changes',
        on_delete=models.CASCADE,
    )
    action = models.ForeignKey(
        to=BaseAction,
        verbose_name=_('Action'),
        on_delete=models.CASCADE,
        related_name='units_changes',
        editable=False,
    )
    volume_change = models.FloatField(
        _('Volume Change'),
    )
    datetime = models.DateTimeField(
        _('Datetime'),
    )

    class Meta:
        indexes = (BTreeIndex(fields=['portfolio', 'datetime']),)
