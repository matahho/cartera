from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction


class UnitsChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolio.Portfolio',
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
        null=True,
    )
    volume_change = models.IntegerField(
        _('Volume Change'),
    )
    datetime = models.DateTimeField(
        _('Datetime'),
    )
