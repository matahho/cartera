from django.db import models
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel


class SecurityAggregation(TimeStampedModel):
    portfolio = models.ForeignKey(
        to='portfolios.Portfolio',
        verbose_name=_('Portfolio'),
        on_delete=models.CASCADE,
        related_name='security_aggregations',
    )
    security = models.ForeignKey(
        to='securities.Security',
        verbose_name=_('Security'),
        related_name='security_aggregations',
        on_delete=models.PROTECT,
    )
    total_tradable_volume = models.IntegerField(_('Total Tradable Volume'))
    total_non_tradable_volume = models.IntegerField(_('Total non Tradable Volume'))

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=['portfolio', 'security'],
                name='portfolio_security_unique_constraint',
            )
        ]

    @property
    def total_volume(self):
        return self.total_tradable_volume + self.total_non_tradable_volume
