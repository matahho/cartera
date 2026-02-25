from django.contrib.postgres.indexes import BTreeIndex
from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from actions.models import BaseAction


class SecurityChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='security_changes',
    )
    security = models.ForeignKey(
        to='securities.Security',
        verbose_name=_('Security'),
        related_name='security_changes',
        on_delete=models.PROTECT,
    )
    action = models.ForeignKey(
        to=BaseAction,
        verbose_name=_('Action'),
        on_delete=models.CASCADE,
        related_name='security_changes',
        editable=False,
    )
    volume_change = models.BigIntegerField(
        _('Volume Change'),
    )
    is_tradable = models.BooleanField(_('Is Tradable'), default=True)
    datetime = models.DateTimeField(
        _('Time of Change'),
    )

    class Meta:
        indexes = (BTreeIndex(fields=['portfolio', 'datetime']),)
