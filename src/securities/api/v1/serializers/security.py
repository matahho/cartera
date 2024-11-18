from rest_framework import serializers

from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from securities.api.v1.serializers import SecurityPerformanceSerializer
from securities.models import SecurityAggregation, Security
from securities.models.industry_choices import get_industry_name
from securities.models.security import SecurityTypeChoices
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)
from securities.utils import is_stock_right_security


class SecurityPerformanceWithPortfolioSerializer(SecurityPerformanceSerializer):
    portfolio = PortfolioMinimalSerializer(source='security_aggregation.portfolio')
    total_volume = serializers.SerializerMethodField()
    total_tradable_volume = serializers.FloatField(
        read_only=True, source='security_aggregation.total_tradable_volume'
    )
    total_non_tradable_volume = serializers.FloatField(
        read_only=True, source='security_aggregation.total_non_tradable_volume'
    )

    class Meta(SecurityPerformanceSerializer.Meta):
        fields = SecurityPerformanceSerializer.Meta.fields + [
            'portfolio',
            'total_volume',
            'total_tradable_volume',
            'total_non_tradable_volume',
        ]

    def get_total_volume(self, obj) -> float:
        return (
            obj.security_aggregation.total_tradable_volume
            + obj.security_aggregation.total_non_tradable_volume
        )


class SecurityForPortfolioManagerPerformanceSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    close_price = serializers.IntegerField(source='security.live_close_price')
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
        return sum(
            performance.security_aggregation.total_volume
            for performance in obj.performances
        )

    def get_total_tradable_volume(self, obj) -> int:
        return sum(
            performance.security_aggregation.total_tradable_volume
            for performance in obj.performances
        )

    def get_total_non_tradable_volume(self, obj) -> int:
        return sum(
            performance.security_aggregation.total_non_tradable_volume
            for performance in obj.performances
        )

    def get_is_stock_right(self, obj) -> bool:
        return is_stock_right_security(obj.security)

    def get_industry_name(self, obj) -> str:
        return get_industry_name(obj.security.industry_code)


class SecurityMinimalSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='enigma_id')

    class Meta:
        model = Security
        fields = ['id', 'name', 'symbol', 'security_type']


class SecuritySerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    security_type = serializers.ChoiceField(
        source='security.security_type', choices=SecurityTypeChoices.choices
    )
    performance = serializers.SerializerMethodField()
    industry_code = serializers.CharField(source='security.industry_code')
    industry_name = serializers.SerializerMethodField()
    is_stock_right = serializers.SerializerMethodField()

    class Meta:
        model = SecurityAggregation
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
        ]

    def get_industry_name(self, obj) -> str:
        return get_industry_name(obj.security.industry_code)

    def get_is_stock_right(self, obj) -> bool:
        return is_stock_right_security(obj.security)

    def get_performance(self, obj) -> SecurityPerformanceSerializer:
        performance = obj.security_performance
        performance.__class__ = SecurityPerformanceWithDateTime
        performance.set_datetime(self.context['datetime'])
        return SecurityPerformanceSerializer(performance).data
