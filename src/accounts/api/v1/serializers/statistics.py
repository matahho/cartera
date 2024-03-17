from django.db.models import Q
from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from accounts.models import PortfolioManagerStatistics
from portfolios.api.v1.serializers.mixins import DistributionMixin
from securities.models import SecurityAggregation, Security
from xtra.market_data import get_market_index_return_for_a_day


class PortfolioManagerStatisticsSerializer(
    serializers.ModelSerializer, DistributionMixin
):
    portfolio_manager = serializers.HiddenField(default=CurrentUserDefault())
    value_of_securities_minus_commission = serializers.SerializerMethodField()

    class Meta:
        model = PortfolioManagerStatistics
        fields = (
            'portfolio_manager',
            'industry_distribution',
            'security_distribution',
            'aum',
            'aum_minus_commission',
            'balance',
            'total_nav',
            'total_nav_minus_commission',
            'value_of_securities',
            'value_of_securities_minus_commission',
            'twrr',
            'daily_twrr',
            'monthly_twrr',
            'annual_twrr',
            'gain',
            'daily_gain',
            'monthly_gain',
            'annual_gain',
            'value_of_receivables',
        )

    def _get_aggregation_queryset(self, **queryset_kwargs):
        return SecurityAggregation.objects.filter(
            Q(total_tradable_volume__gt=0) | Q(total_non_tradable_volume__gt=0),
            portfolio__portfolio_manager=CurrentUserDefault()(self),
        ).select_related('security')

    def get_value_of_securities_minus_commission(self, obj):
        return obj.value_of_securities * (
            1 - Security.STOCK_SALE_DEFAULT_COMMISSION_RATE
        )


class PortfolioManagerPerformanceSerializer(serializers.ModelSerializer):
    market_index_return = serializers.SerializerMethodField()
    twrr = serializers.DecimalField(max_digits=36, decimal_places=2)

    class Meta:
        model = PortfolioManagerStatistics
        fields = ('date', 'market_index_return', 'aum', 'twrr', 'total_nav')

    def get_market_index_return(self, obj):
        portfolio_start_date = self._get_portfolio_investment_start_date(
            obj.portfolio_manager
        )
        return round(
            get_market_index_return_for_a_day(portfolio_start_date, obj.date), 2
        )

    def _get_portfolio_investment_start_date(self, portfolio_manager):
        first_stat = PortfolioManagerStatistics.objects.filter(
            portfolio_manager=portfolio_manager
        ).first()
        return first_stat.date if first_stat else portfolio_manager.created
