from typing import Literal
from rest_framework import serializers
from rest_framework_dataclasses.serializers import DataclassSerializer

from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from securities.api.v1.serializers import SecurityPerformanceSerializer
from securities.industry_cache import IndustryRepository
from securities.models import (
    Security,
)
from securities.models.fund_details import FundTypeChoices, FundDetail
from securities.models.security import SecurityTypeChoices
from securities.security_performance import SecurityPerformance


class SecurityPerformanceWithPortfolioSerializer(SecurityPerformanceSerializer):
    portfolio = PortfolioMinimalSerializer()

    class Meta(SecurityPerformanceSerializer.Meta):
        fields = SecurityPerformanceSerializer.Meta.fields + [
            'portfolio',
            'total_volume',
            'total_tradable_volume',
            'total_non_tradable_volume',
        ]


class SecurityForPortfolioManagerPerformanceSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    performance = SecurityPerformanceSerializer(source='aggregated_performance')
    children = SecurityPerformanceWithPortfolioSerializer(
        many=True, source='performances', read_only=True
    )
    total_volume = serializers.SerializerMethodField()
    total_tradable_volume = serializers.SerializerMethodField()
    total_non_tradable_volume = serializers.SerializerMethodField()
    is_stock_right = serializers.SerializerMethodField()
    name = serializers.CharField(source='security.name')
    security_type = serializers.CharField(source='security.security_type')
    symbol = serializers.CharField(source='security.symbol')
    industry_code = serializers.CharField(source='security.industry_code')
    industry_name = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'name',
            'symbol',
            'industry_name',
            'industry_code',
            'id',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'is_stock_right',
            'security_type',
        )

    def get_id(self, obj):
        return obj.security.enigma_id

    def get_total_volume(self, obj) -> int:
        return sum(performance.total_volume for performance in obj.performances)

    def get_total_tradable_volume(self, obj) -> int:
        return sum(
            performance.total_tradable_volume for performance in obj.performances
        )

    def get_total_non_tradable_volume(self, obj) -> int:
        return sum(
            performance.total_non_tradable_volume for performance in obj.performances
        )

    def get_is_stock_right(self, obj) -> bool:
        return obj.security.security_type == SecurityTypeChoices.STOCK_RIGHT

    def get_industry_name(self, obj) -> str:
        return IndustryRepository().get_name(obj.security.industry_code)


class SecurityMinimalSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='enigma_id')

    class Meta:
        model = Security
        fields = ['id', 'name', 'symbol', 'security_type']


class SecurityPerformanceForSummarySerializer(DataclassSerializer):
    id = serializers.CharField(source='security_with_trade_market.enigma_id')
    symbol = serializers.CharField(source='security_with_trade_market.symbol')
    volume = serializers.IntegerField(source='total_volume')

    class Meta:
        dataclass = SecurityPerformance
        fields = ['id', 'symbol', 'volume', 'value']


class PortfolioSummarySerializer(serializers.Serializer):
    aum = serializers.FloatField()
    securities = SecurityPerformanceForSummarySerializer(many=True, read_only=True)
    name = serializers.CharField()


class SecuritySerializer(DataclassSerializer):
    id = serializers.CharField(source='security_with_trade_market.enigma_id')
    name = serializers.CharField(source='security_with_trade_market.name')
    symbol = serializers.CharField(source='security_with_trade_market.symbol')
    security_type = serializers.ChoiceField(
        source='security_with_trade_market.security_type',
        choices=SecurityTypeChoices.choices,
    )
    performance = serializers.SerializerMethodField()
    industry_code = serializers.CharField(
        source='security_with_trade_market.industry_code'
    )
    industry_name = serializers.SerializerMethodField()
    is_stock_right = serializers.SerializerMethodField()
    fund_type = serializers.SerializerMethodField()

    class Meta:
        dataclass = SecurityPerformance
        fields = [
            'id',
            'name',
            'symbol',
            'total_volume',
            'performance',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'industry_code',
            'industry_name',
            'is_stock_right',
            'security_type',
            'close_price',
            'yesterday_price',
            'fund_type',
        ]

    def get_industry_name(self, obj) -> str:
        return IndustryRepository().get_name(
            obj.security_with_trade_market.industry_code
        )

    def get_is_stock_right(self, obj) -> bool:
        return (
            obj.security_with_trade_market.security_type
            == SecurityTypeChoices.STOCK_RIGHT
        )

    def get_performance(self, obj) -> SecurityPerformanceSerializer:
        data = SecurityPerformanceSerializer(obj).data
        data.pop('total_volume')
        data.pop('close_price')
        data.pop('yesterday_price')
        return data

    def get_fund_type(self, obj) -> Literal[FundTypeChoices.values + [None]]:
        try:
            return obj.security_with_trade_market.fund_detail.fund_type
        except FundDetail.DoesNotExist:
            return None
