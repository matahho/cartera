from typing import List, TypedDict

from rest_framework import serializers
from rest_framework.serializers import SerializerMetaclass

from securities.models.industry_choices import get_industry_name


class IndustryDistribution(TypedDict):
    industry_code: str
    industry_name: str
    value: float


class IndustryDistributionMixin(metaclass=SerializerMetaclass):
    industry_distribution = serializers.SerializerMethodField(read_only=True)

    def _get_aggregation_queryset(self):
        raise NotImplementedError

    def get_industry_distribution(self, obj) -> List[IndustryDistribution]:
        aggregations = self._get_aggregation_queryset()
        industry_distribution = self._get_industry_distribution_of_portfolio(
            aggregations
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

    def _get_industry_distribution_of_portfolio(self, aggregations):
        industry_distribution = {}
        for item in aggregations:
            industry_code = item.security.industry_code
            security_value = item.security.get_live_price() * item.total_volume
            if industry_code in industry_distribution:
                industry_distribution[industry_code] += security_value
            else:
                industry_distribution[industry_code] = security_value

        return industry_distribution
