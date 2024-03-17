from django.db.models import Q
from rest_framework import serializers

from portfolios.api.v1.serializers.mixins import DistributionMixin
from portfolios.models import PortfolioStatistics
from securities.models import SecurityAggregation, Security


class PortfolioStatisticsSerializer(serializers.ModelSerializer, DistributionMixin):
    value_of_securities_minus_commission = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'units',
            'nav_per_unit',
            'aum',
            'aum_minus_commission',
            'industry_distribution',
            'security_distribution',
            'balance',
            'daily_twrr',
            'monthly_twrr',
            'annual_twrr',
            'monthly_mwrr',
            'annual_mwrr',
            'daily_mwrr',
            'mwrr',
            'twrr',
            'total_nav',
            'total_nav_minus_commission',
            'value_of_securities',
            'value_of_securities_minus_commission',
            'gain',
            'daily_gain',
            'monthly_gain',
            'annual_gain',
            'value_of_receivables',
        )
        model = PortfolioStatistics

    def _get_aggregation_queryset(self):
        return SecurityAggregation.objects.filter(
            Q(total_tradable_volume__gt=0) | Q(total_non_tradable_volume__gt=0),
            portfolio=self.instance.portfolio,
        ).select_related('security')

    def get_value_of_securities_minus_commission(self, obj):
        return obj.value_of_securities * (
            1 - Security.STOCK_SALE_DEFAULT_COMMISSION_RATE
        )


class PortfolioStatisticsMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioStatistics
        fields = (
            'aum',
            'total_nav',
            'total_nav_minus_commission',
            'twrr',
            'monthly_twrr',
            'annual_twrr',
            'daily_twrr',
            'daily_mwrr',
            'mwrr',
            'monthly_mwrr',
            'annual_mwrr',
            'balance',
        )
