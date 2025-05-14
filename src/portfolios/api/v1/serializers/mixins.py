import datetime
from typing import List, TypedDict
from rest_framework import serializers
from rest_framework.serializers import SerializerMetaclass
from securities.models import Security, Industry
from securities.price_v2 import Price


class IndustryDistribution(TypedDict):
    industry_code: str
    industry_name: str
    value: float


class SecurityDistribution(TypedDict):
    total_value: float
    name: str
    id: str
    symbol: str


class SecurityTypeDistribution(TypedDict):
    total_value: float
    security_type: str


class DistributionMixin(metaclass=SerializerMetaclass):
    industry_distribution = serializers.SerializerMethodField()
    security_distribution = serializers.SerializerMethodField()
    security_type_distribution = serializers.SerializerMethodField()

    def _get_aggregation_queryset(self):
        raise NotImplementedError

    def get_industry_distribution(self, obj) -> List[IndustryDistribution]:
        aggregations = self._get_aggregation_queryset()
        industry_distribution = self._get_industry_distribution_raw_data(aggregations)
        industry_distribution_repr = []
        for industry_code, value in industry_distribution.items():
            if value > 0:
                try:
                    industry_name = Industry.objects.get(
                        industry_code=industry_code
                    ).name
                except Industry.DoesNotExist:
                    industry_name = 'سایر'
                industry_distribution_repr.append(
                    IndustryDistribution(
                        industry_code=industry_code,
                        value=value,
                        industry_name=industry_name,
                    )
                )
        return industry_distribution_repr

    def _get_industry_distribution_raw_data(self, aggregations):
        industry_distribution = {}
        for item in aggregations:
            industry_code = item.security.industry_code
            security_price = (
                Price().get_price_of_security_for_a_date(
                    item.security.enigma_id, self._get_distribution_target_date()
                )
                or Security.SECURITY_NOMINAL_PRICE
            )
            security_value = security_price * item.total_volume
            if industry_code in industry_distribution:
                industry_distribution[industry_code] += security_value
            else:
                industry_distribution[industry_code] = security_value

        return industry_distribution

    def _get_security_distribution_raw_data(self, aggregations):
        security_distribution = {}
        for item in aggregations:
            security = item.security
            security_price = (
                Price().get_price_of_security_for_a_date(
                    security.enigma_id, self._get_distribution_target_date()
                )
                or Security.SECURITY_NOMINAL_PRICE
            )
            security_value = security_price * item.total_volume
            if security in security_distribution:
                security_distribution[security] += security_value
            else:
                security_distribution[security] = security_value

        return security_distribution

    def get_security_distribution(self, obj) -> List[SecurityDistribution]:
        aggregations = self._get_aggregation_queryset()
        security_distribution = self._get_security_distribution_raw_data(aggregations)
        industry_distribution_repr = []
        for security, total_value in security_distribution.items():
            if total_value > 0:
                industry_distribution_repr.append(
                    SecurityDistribution(
                        total_value=total_value,
                        name=security.name,
                        symbol=security.symbol,
                        id=security.enigma_id,
                    )
                )
        return industry_distribution_repr

    def get_security_type_distribution(self, obj) -> List[SecurityTypeDistribution]:
        aggregations = self._get_aggregation_queryset()
        security_type_dist = self._get_security_type_distribution_raw_data(aggregations)
        security_type_distribution_repr = []
        for security_type, value in security_type_dist.items():
            if value > 0:
                security_type_distribution_repr.append(
                    SecurityTypeDistribution(
                        security_type=security_type,
                        total_value=value,
                    )
                )
        return security_type_distribution_repr

    def _get_security_type_distribution_raw_data(self, aggregations):
        security_type_distribution = {}
        for item in aggregations:
            security_type = item.security.security_type
            security_price = (
                Price().get_price_of_security_for_a_date(
                    item.security.enigma_id, self._get_distribution_target_date()
                )
                or Security.SECURITY_NOMINAL_PRICE
            )
            security_value = security_price * item.total_volume
            if security_type in security_type_distribution:
                security_type_distribution[security_type] += security_value
            else:
                security_type_distribution[security_type] = security_value

        return security_type_distribution

    def _get_distribution_target_date(self) -> datetime.date:
        raise NotImplementedError
