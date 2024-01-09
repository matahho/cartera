from rest_framework import serializers

from portfolios.api.v1.serializers.mixins import IndustryDistributionMixin
from portfolios.models import PortfolioStatistics
from securities.models import SecurityAggregation


class SecurityDistributionSerializer(serializers.ModelSerializer):
    total_value = serializers.SerializerMethodField()
    name = serializers.CharField(source='security.name')
    id = serializers.CharField(source='security.enigma_id')
    symbol = serializers.CharField(source='security.symbol')

    class Meta:
        model = SecurityAggregation
        fields = ('total_value', 'name', 'id', 'symbol')

    def get_total_value(self, obj: SecurityAggregation):
        return obj.total_volume * obj.security.get_live_price()


class PortfolioStatisticsSerializer(
    serializers.ModelSerializer, IndustryDistributionMixin
):
    industry_distribution = serializers.SerializerMethodField()
    security_distribution = SecurityDistributionSerializer(
        source='portfolio.security_aggregations', many=True
    )

    class Meta:
        fields = (
            'units',
            'nav_per_unit',
            'aum',
            'industry_distribution',
            'security_distribution',
            'balance',
            'daily_twrr',
            'monthly_twrr',
            'annual_twrr',
            'monthly_mwrr',
            'annual_mwrr',
            'mwrr',
            'twrr',
            'total_nav',
            'value_of_securities',
            'gain',
            'daily_gain',
            'monthly_gain',
            'annual_gain',
        )
        model = PortfolioStatistics

    def _get_aggregation_queryset(self):
        return SecurityAggregation.objects.filter(
            portfolio=self.instance.portfolio
        ).select_related('security')


class PortfolioStatisticsMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = PortfolioStatistics
        fields = (
            'aum',
            'total_nav',
            'monthly_twrr',
            'annual_twrr',
            'daily_twrr',
            'balance',
        )
