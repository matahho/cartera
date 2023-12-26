from django.db.models import Sum
from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault

from balance.models import BalanceChange
from portfolios.api.v1.serializers import SecurityDistributionSerializer
from portfolios.api.v1.serializers.mixins import IndustryDistributionMixin
from portfolios.models import PortfolioStatistics
from securities.models import SecurityAggregation


class PortfolioManagerAllSecurityAggregations:
    requires_context = True

    def __call__(self, field):
        user = CurrentUserDefault()(field)
        return SecurityAggregation.objects.filter(portfolio__portfolio_manager=user)


class PortfolioManagerStatisticsSerializer(
    serializers.Serializer, IndustryDistributionMixin
):
    industry_distribution = serializers.SerializerMethodField()
    security_distribution = SecurityDistributionSerializer(
        default=PortfolioManagerAllSecurityAggregations(), many=True
    )
    portfolio_manager = serializers.HiddenField(default=CurrentUserDefault())
    aum = serializers.SerializerMethodField()

    balance = serializers.SerializerMethodField()
    total_nav = serializers.SerializerMethodField()
    value_of_securities = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'industry_distribution',
            'security_distribution' 'aum',
            'balance',
            'total_nav',
            'value_of_securities',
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

    def get_aum(self, data):
        portfolio_manger = data['portfolio_manager']
        self._fetch_statistics(portfolio_manger)
        if self.statistics:
            return sum([item.aum for item in self.statistics])
        return 0

    def get_total_nav(self, data):
        portfolio_manger = data['portfolio_manager']
        self._fetch_statistics(portfolio_manger)
        if self.statistics:
            return sum([item.total_nav for item in self.statistics])
        return 0

    def get_balance(self, data):
        portfolio_manager = data['portfolio_manager']
        return (
            BalanceChange.objects.filter(
                portfolio__portfolio_manager=portfolio_manager
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )

    def _get_aggregation_queryset(self, **queryset_kwargs):
        return SecurityAggregation.objects.filter(
            portfolio__portfolio_manager=CurrentUserDefault()(self)
        ).select_related('security')

    def get_value_of_securities(self, data):
        portfolio_security_aggregations = SecurityAggregation.objects.filter(
            portfolio__portfolio_manager=data['portfolio_manager']
        )
        security_values = [
            security_aggregation.total_volume
            * security_aggregation.security.get_live_price()
            for security_aggregation in portfolio_security_aggregations
        ]
        return sum(security_values)
