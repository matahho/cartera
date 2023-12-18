from typing import List, TypedDict

from rest_framework import serializers

from portfolio.models import PortfolioStatistics
from securities.models import SecurityAggregation
from securities.models.industry_choices import get_industry_name


class IndustryDistribution(TypedDict):
    industry_code: str
    industry_name: str
    value: float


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


class PortfolioStatisticsSerializer(serializers.ModelSerializer):
    industry_distribution = serializers.SerializerMethodField()
    security_distribution = SecurityDistributionSerializer(
        source='portfolio.security_aggregations', many=True
    )

    class Meta:
        fields = (
            'date',
            'units',
            'nav_per_unit',
            'aum',
            'return_rate',
            'industry_distribution',
            'security_distribution',
        )
        model = PortfolioStatistics

    def get_industry_distribution(self, obj) -> List[IndustryDistribution]:
        industry_distribution = self._get_industry_distribution_of_portfolio(
            obj.portfolio
        )
        industry_distribution_repr = []
        for industry_code, value in industry_distribution.items():
            industry_distribution_repr.append(
                IndustryDistribution(
                    industry_code=industry_code,
                    value=value,
                    industry_name=get_industry_name(industry_code),
                )
            )
        return industry_distribution_repr

    def _get_industry_distribution_of_portfolio(self, portfolio):
        security_aggregations = SecurityAggregation.objects.filter(
            portfolio=portfolio
        ).select_related('security')
        industry_distribution = {}
        for item in security_aggregations:
            industry_code = item.security.industry_code
            security_value = item.security.get_live_price() * item.total_volume
            if industry_code in industry_distribution:
                industry_distribution[industry_code] += security_value
            else:
                industry_distribution[industry_code] = security_value

        return industry_distribution
