from django.db.models import Sum
from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault
from rest_framework.validators import UniqueTogetherValidator

from balance.models import BalanceChange
from portfolios.api.v1.serializers.mixins import IndustryDistributionMixin
from portfolios.api.v1.serializers.portfolio_statistics import (
    SecurityDistributionSerializer,
)
from portfolios.models import Portfolio, PortfolioStatistics
from securities.models import SecurityAggregation


class PortfolioManagerAllSecurityAggregations:
    requires_context = True

    def __call__(self, field):
        user = CurrentUserDefault()(field)
        return SecurityAggregation.objects.filter(portfolio__portfolio_manager=user)


class PortfolioSerializer(serializers.ModelSerializer):
    portfolio_manager = serializers.HiddenField(
        default=CurrentUserDefault(),
    )

    class Meta:
        model = Portfolio
        fields = ['uuid', 'name', 'portfolio_manager']
        read_only_fields = [
            'uuid',
        ]
        validators = [
            UniqueTogetherValidator(
                queryset=Portfolio.objects.all(),
                fields=['name', 'portfolio_manager'],
            )
        ]


class PortfolioDetailedSerializer(
    serializers.ModelSerializer,
):
    class Meta:
        model = Portfolio
        fields = [
            'uuid',
            'name',
        ]
        read_only_fields = [
            'uuid',
        ]


class AggregatedPortfolioStatisticsSerializer(
    serializers.Serializer, IndustryDistributionMixin
):
    industry_distribution = serializers.SerializerMethodField()
    security_distribution = SecurityDistributionSerializer(
        default=PortfolioManagerAllSecurityAggregations(), many=True
    )
    portfolio_manager = serializers.HiddenField(default=CurrentUserDefault())
    sum_of_aums = serializers.SerializerMethodField()

    sum_of_balances = serializers.SerializerMethodField()
    sum_of_total_navs = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'industry_distribution',
            'sum_of_aums',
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

    def get_sum_of_aums(self, data):
        portfolio_manger = data['portfolio_manager']
        self._fetch_statistics(portfolio_manger)
        if self.statistics:
            return sum([item.aum for item in self.statistics])
        return 0

    def get_sum_of_total_navs(self, data):
        portfolio_manger = data['portfolio_manager']
        self._fetch_statistics(portfolio_manger)
        if self.statistics:
            return sum([item.total_nav for item in self.statistics])
        return 0

    def get_sum_of_balances(self, data):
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
