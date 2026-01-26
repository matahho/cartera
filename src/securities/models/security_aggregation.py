from django.db import models
from django.db.models import Sum, Q
from django.utils.translation import gettext_lazy as _
from model_utils.models import TimeStampedModel

from securities.models import SecurityChange
from securities.models.security import OPTION_TYPES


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
    def get_total_tradable_shares_count_for_a_datetime(security, filter_kwargs):
        return SecurityAggregation.get_total_shares_count_of_a_security(
            security, filter_kwargs
        ) - SecurityAggregation.get_total_non_tradable_shares_count_for_a_datetime(
            security, filter_kwargs
        )

    @staticmethod
    def get_total_non_tradable_shares_count_for_a_datetime(security, filter_kwargs):
        total = (
            SecurityChange.objects.filter(
                security=security, is_tradable=False, **filter_kwargs
            ).aggregate(total=Sum('volume_change'))['total']
            or 0
        )
        return total

    @staticmethod
    def get_total_shares_count_of_a_security(security, filter_kwargs):
        total = (
            SecurityChange.objects.filter(security=security, **filter_kwargs)
        ).aggregate(total=Sum('volume_change'))['total'] or 0
        return total

    @staticmethod
    def get_traded_stocks_for_a_datetime(
        datetime, filter_kwargs, include_sold
    ) -> dict[str, int]:
        owned_stocks = (
            SecurityChange.objects.filter(datetime__lte=datetime, **filter_kwargs)
            .exclude(security__security_type__in=OPTION_TYPES)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
        )
        stocks_dict = {}
        for item in owned_stocks:
            stocks_dict[item['security__enigma_id']] = item['total_volume']
        if include_sold:
            return stocks_dict
        return {k: volume for k, volume in stocks_dict.items() if volume != 0}

    @staticmethod
    def get_traded_securities_for_a_datetime(
        datetime, filter_kwargs, include_sold
    ) -> dict[str, int]:
        owned_securities = (
            SecurityChange.objects.filter(datetime__lte=datetime, **filter_kwargs)
            .values('security__enigma_id')
            .order_by('security__enigma_id')
            .annotate(total_volume=Sum('volume_change'))
        )
        stocks_dict = {}
        for item in owned_securities:
            stocks_dict[item['security__enigma_id']] = item['total_volume']
        if include_sold:
            return stocks_dict
        return {k: volume for k, volume in stocks_dict.items() if volume != 0}

    @staticmethod
    def get_tradable_and_non_tradable_stocks_of_a_portfolio_for_a_datetime(
        portfolio, datetime, include_sold
    ):
        qs = (
            SecurityChange.objects.filter(portfolio=portfolio, datetime__lte=datetime)
            .exclude(security__security_type__in=OPTION_TYPES)
            .values('security_id')
            .annotate(
                tradable_volume=Sum('volume_change', filter=Q(is_tradable=True)),
                non_tradable_volume=Sum('volume_change', filter=Q(is_tradable=False)),
            )
        )
        return {
            item['security_id']: {
                'tradable_volume': item['tradable_volume'] or 0,
                'non_tradable_volume': item['non_tradable_volume'] or 0,
            }
            for item in qs
            if include_sold or item['tradable_volume'] or item['non_tradable_volume']
        }

    @staticmethod
    def get_volume_of_options_of_a_portfolio_for_a_datetime(
        portfolio, datetime, include_sold
    ):
        qs = (
            SecurityChange.objects.filter(
                portfolio=portfolio,
                datetime__lte=datetime,
                security__security_type__in=OPTION_TYPES,
            )
            .values('security_id')
            .annotate(
                volume=Sum('volume_change', filter=Q(is_tradable=True)),
            )
        )
        return {
            item['security_id']: {
                'volume': item['volume'] or 0,
            }
            for item in qs
            if include_sold or item['volume']
        }

    @staticmethod
    def get_tradable_and_non_tradable_of_a_security_for_portfolio_for_a_datetime(
        portfolio, security_id, datetime
    ):
        data = (
            SecurityChange.objects.filter(
                portfolio=portfolio, datetime__lte=datetime, security_id=security_id
            )
            .order_by('security_id')
            .values('security_id')
            .aggregate(
                tradable_volume=Sum('volume_change', filter=Q(is_tradable=True)),
                non_tradable_volume=Sum('volume_change', filter=Q(is_tradable=False)),
            )
        )
        if data is None:
            return 0, 0

        return data['tradable_volume'], data['non_tradable_volume']
