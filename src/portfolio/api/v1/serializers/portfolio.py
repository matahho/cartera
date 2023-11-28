from typing import List, TypedDict

from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault
from rest_framework.validators import UniqueTogetherValidator

from portfolio.models import Portfolio
from securities.models import SecurityAggregation
from securities.models.industry_choices import get_industry_name


class IndustryDistribution(TypedDict):
    industry_code: str
    industry_name: str
    value: float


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


class PortfolioDetailedSerializer(serializers.ModelSerializer):
    security_distribution_by_industry = serializers.SerializerMethodField(
        read_only=True
    )

    class Meta:
        model = Portfolio
        fields = ['uuid', 'name', 'security_distribution_by_industry']
        read_only_fields = [
            'uuid',
        ]

    def get_security_distribution_by_industry(self, obj) -> List[IndustryDistribution]:
        industry_distribution = self._get_industry_distribution_of_portfolio(obj)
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
