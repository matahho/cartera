from typing import List, TypedDict

from django.db.models import Sum
from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from accounts.models import PortfolioManagerStatistics
from balance.models import BalanceChange
from portfolios.api.v1.serializers.mixins import IndustryDistributionMixin
from portfolios.models import PortfolioStatistics
from securities.models import SecurityAggregation


class SecurityDistribution(TypedDict):
    total_value: float
    name: str
    id: str
    symbol: str


class PortfolioManagerStatisticsSerializer(
    serializers.ModelSerializer, IndustryDistributionMixin
):
    industry_distribution = serializers.SerializerMethodField()
    security_distribution = serializers.SerializerMethodField()
    portfolio_manager = serializers.HiddenField(default=CurrentUserDefault())
    aum = serializers.SerializerMethodField()

    balance = serializers.SerializerMethodField()
    total_nav = serializers.SerializerMethodField()
    value_of_securities = serializers.SerializerMethodField()

    class Meta:
        model = PortfolioManagerStatistics
        fields = (
            'portfolio_manager',
            'industry_distribution',
            'security_distribution',
            'aum',
            'balance',
            'total_nav',
            'value_of_securities',
            'twrr',
            'daily_twrr',
            'monthly_twrr',
            'annual_twrr',
            'gain',
            'daily_gain',
            'monthly_gain',
            'annual_gain',
        )

    def _fetch_statistics(self, portfolio_manager):
        if hasattr(self, 'statistics') and self.statistics:
            return self.statistics
        self.statistics = list(
            PortfolioStatistics.objects.filter(
                portfolio__portfolio_manager=portfolio_manager
            )
            .order_by('portfolio_id', '-date')
            .distinct(
                'portfolio',
            )
        )
        return self.statistics

    def get_aum(self, obj):
        self._fetch_statistics(obj.portfolio_manager)
        if self.statistics:
            return sum([item.aum for item in self.statistics])
        return 0

    def get_total_nav(self, obj):
        self._fetch_statistics(obj.portfolio_manager)
        if self.statistics:
            return sum([item.total_nav for item in self.statistics])
        return 0

    def get_balance(self, obj):
        return (
            BalanceChange.objects.filter(
                portfolio__portfolio_manager=obj.portfolio_manager
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )

    def _get_aggregation_queryset(self, **queryset_kwargs):
        return SecurityAggregation.objects.filter(
            portfolio__portfolio_manager=CurrentUserDefault()(self)
        ).select_related('security')

    def get_value_of_securities(self, obj):
        portfolio_security_aggregations = SecurityAggregation.objects.filter(
            portfolio__portfolio_manager=obj.portfolio_manager
        )
        security_values = [
            security_aggregation.total_volume
            * security_aggregation.security.get_live_price()
            for security_aggregation in portfolio_security_aggregations
        ]
        return sum(security_values)

    def get_security_distribution(self, obj) -> List[SecurityDistribution]:
        aggregations = self._get_aggregation_queryset()
        security_distribution = self._get_security_distibution_of_portfolio_manager(
            aggregations
        )
        industry_distribution_repr = []
        for security, total_value in security_distribution.items():
            industry_distribution_repr.append(
                SecurityDistribution(
                    total_value=total_value,
                    name=security.name,
                    symbol=security.symbol,
                    id=security.enigma_id,
                )
            )
        return industry_distribution_repr

    def _get_security_distibution_of_portfolio_manager(self, aggregations):
        security_distribution = {}
        for item in aggregations:
            security = item.security
            security_value = security.get_live_price() * item.total_volume
            if security in security_distribution:
                security_distribution[security] += security_value
            else:
                security_distribution[security] = security_value

        return security_distribution
