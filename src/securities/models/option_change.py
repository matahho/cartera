from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction


class OptionValueChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='option_value_changes',
    )
    action = models.ForeignKey(
        to=BaseAction,
        verbose_name=_('Action'),
        on_delete=models.CASCADE,
        related_name='option_value_changes',
        editable=False,
    )
    value_change = models.IntegerField(
        _('Value Change'),
    )
    datetime = models.DateTimeField(
        _('Time of Change'),
    )

    class Meta:
        indexes = [models.Index(fields=['portfolio'])]
