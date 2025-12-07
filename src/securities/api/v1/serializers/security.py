from rest_framework import serializers

from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from securities.api.v1.serializers import SecurityPerformanceSerializer
from securities.industry_cache import IndustryCache
from securities.models import (
    SecurityAggregation,
    Security,
    SecurityWithTradeMarket,
)
from securities.models.security import SecurityTypeChoices
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)
from securities.price_v2 import Price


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
        return obj.security.security_type == SecurityTypeChoices.STOCK_RIGHT

    def get_industry_name(self, obj) -> str:
        return IndustryCache().get_name(obj.security.industry_code)


class SecurityMinimalSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='enigma_id')

    class Meta:
        model = Security
        fields = ['id', 'name', 'symbol', 'security_type']


class SecuritySummarySerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='security.enigma_id')
    symbol = serializers.CharField(source='security.symbol')
    volume = serializers.IntegerField(source='total_volume')
    value = serializers.SerializerMethodField()

    class Meta:
        model = SecurityAggregation
        fields = ['id', 'symbol', 'volume', 'value']

    def get_value(self, obj) -> float:
        datetime = self.context.get('datetime')
        performance = obj.security_performance
        performance.__class__ = SecurityPerformanceWithDateTime
        performance.set_security_with_trade_market(
            SecurityWithTradeMarket.objects.prefetch_related(
                'underwrite_detail',
            ).get(id=performance.security_aggregation.security.id)
        )
        performance.set_datetime(datetime)
        return performance.value


class PortfolioSummarySerializer(serializers.Serializer):
    aum = serializers.FloatField()
    securities = SecuritySummarySerializer(many=True, read_only=True)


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
    close_price = serializers.SerializerMethodField()
    yesterday_price = serializers.SerializerMethodField()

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
            'close_price',
            'yesterday_price',
        ]

    def get_industry_name(self, obj) -> str:
        return IndustryCache().get_name(obj.security.industry_code)

    def get_is_stock_right(self, obj) -> bool:
        return obj.security.security_type == SecurityTypeChoices.STOCK_RIGHT

    def get_performance(self, obj) -> SecurityPerformanceSerializer:
        performance = obj.security_performance
        performance.__class__ = SecurityPerformanceWithDateTime
        if not hasattr(performance, 'security_with_trade_market'):
            performance.set_security_with_trade_market(
                SecurityWithTradeMarket.objects.prefetch_related(
                    'underwrite_detail',
                ).get(id=performance.security_aggregation.security.id)
            )
        performance.set_datetime(self.context['datetime'])
        return SecurityPerformanceSerializer(performance).data

    def get_close_price(self, obj):
        return Price().get_price_of_security_for_a_date(
            obj.security.enigma_id, self.context['datetime'].date()
        )

    def get_yesterday_price(self, obj):
        return Price().get_yesterday_price_of_security_for_a_date(
            obj.security.enigma_id, self.context['datetime'].date()
        )
