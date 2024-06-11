from django.db import models
from django.db.models import Sum
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from securities.models import SecurityChange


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
        related_name='+',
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

    @staticmethod
    def get_total_tradable_shares_count_for_a_datetime(
        security, target_datetime, portfolio
    ):
        return (
            SecurityChange.objects.filter(
                datetime__lte=target_datetime,
                portfolio=portfolio,
                security=security,
                is_tradable=True,
            ).aggregate(total=Sum('volume_change'))['total']
            or 0
        )

    @staticmethod
    def get_total_non_tradable_shares_count_for_a_datetime(
        security, target_datetime, portfolio
    ):
        return (
            SecurityChange.objects.filter(
                datetime__lte=target_datetime,
                portfolio=portfolio,
                security=security,
                is_tradable=False,
            ).aggregate(total=Sum('volume_change'))['total']
            or 0
        )

    @staticmethod
    def get_total_shares_count_for_a_datetime(security, target_datetime, portfolio):
        return (
            SecurityChange.objects.filter(
                datetime__lte=target_datetime,
                portfolio=portfolio,
                security=security,
            ).aggregate(total=Sum('volume_change'))['total']
            or 0
        )
