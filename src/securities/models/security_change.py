from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class SecurityChange(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolio.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='security_changes'
    )
    security = models.ForeignKey(
        to='securities.Security',
        verbose_name=_('Security'),
        related_name='security_changes',
        on_delete=models.PROTECT
    )
    volume_change = models.IntegerField(
        _('Volume Change'),
    )
    is_tradable = models.BooleanField(
        _('Is Tradable'),
        default=True
    )

    class Meta:
        indexes = [
            models.Index(fields=['portfolio', 'is_tradable'])
        ]



