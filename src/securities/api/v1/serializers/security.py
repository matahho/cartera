from django.db.models import Sum
from rest_framework import serializers

from portfolios.api.v1.serializers.portfolio import PortfolioMinimalSerializer
from securities.api.v1.serializers import SecurityPerformanceSerializer
from securities.models import SecurityAggregation, Security
from securities.models.industry_choices import get_industry_name
from securities import price
from securities.utils import is_stock_right_security


class SecurityPerformanceWithPortfolioSerializer(SecurityPerformanceSerializer):
    portfolio = PortfolioMinimalSerializer(source='security_aggregation.portfolio')
    last_price = serializers.IntegerField(
        source='security_aggregation.security.live_last_price'
    )
    close_price = serializers.IntegerField(
        source='security_aggregation.security.live_close_price'
    )
    total_volume = serializers.SerializerMethodField()
    total_tradable_volume = serializers.FloatField(
        read_only=True, source='security_aggregation.total_tradable_volume'
    )
    total_non_tradable_volume = serializers.FloatField(
        read_only=True, source='security_aggregation.total_non_tradable_volume'
    )
    yesterday_price = serializers.SerializerMethodField()

    class Meta(SecurityPerformanceSerializer.Meta):
        fields = SecurityPerformanceSerializer.Meta.fields + [
            'portfolio',
            'last_price',
            'close_price',
            'total_volume',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'yesterday_price',
        ]

    def get_total_volume(self, obj) -> float:
        return (
            obj.security_aggregation.total_tradable_volume
            + obj.security_aggregation.total_non_tradable_volume
        )

    def get_yesterday_price(self, obj) -> int:
        return (
            price.get_yesterday_price_of_a_security(obj.security_aggregation.security)
            or Security.SECURITY_NOMINAL_PRICE
        )


class SecurityForPortfolioManagerPerformanceSerializer(serializers.Serializer):
    id = serializers.SerializerMethodField()
    last_price = serializers.IntegerField(source='security.live_last_price')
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
    symbol = serializers.CharField(source='security.symbol')
    industry_code = serializers.CharField(source='security.industry_code')
    industry_name = serializers.SerializerMethodField()
    yesterday_price = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'name',
            'symbol',
            'industry_name',
            'industry_code',
            'id',
            'last_price',
            'close_price',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'is_stock_right',
            'yesterday_price',
        )

    def get_id(self, obj):
        return obj.security.enigma_id

    def get_total_volume(self, obj) -> int:
        total_volume = SecurityAggregation.objects.filter(
            portfolio__portfolio_manager=obj.portfolio_manager,
            security=obj.security,
        ).aggregate(
            total_tradable=Sum('total_tradable_volume'),
            total_non_tradable=Sum('total_non_tradable_volume'),
        )
        return total_volume['total_tradable'] + total_volume['total_non_tradable']

    def get_total_tradable_volume(self, obj) -> int:
        total_volume = SecurityAggregation.objects.filter(
            portfolio__portfolio_manager=obj.portfolio_manager,
            security=obj.security,
        ).aggregate(
            total_tradable=Sum('total_tradable_volume'),
        )
        return total_volume['total_tradable']

    def get_total_non_tradable_volume(self, obj) -> int:
        total_volume = SecurityAggregation.objects.filter(
            portfolio__portfolio_manager=obj.portfolio_manager,
            security=obj.security,
        ).aggregate(
            total_non_tradable=Sum('total_non_tradable_volume'),
        )
        return total_volume['total_non_tradable']

    def get_is_stock_right(self, obj) -> bool:
        return is_stock_right_security(obj.security)

    def get_industry_name(self, obj) -> str:
        return get_industry_name(obj.security.industry_code)

    def get_yesterday_price(self, obj) -> int:
        return (
            price.get_yesterday_price_of_a_security(obj.security)
            or Security.SECURITY_NOMINAL_PRICE
        )


class SecurityMinimalSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='enigma_id')

    class Meta:
        model = Security
        fields = [
            'id',
            'name',
            'symbol',
        ]


class SecuritySerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    last_price = serializers.IntegerField(source='security.live_last_price')
    close_price = serializers.IntegerField(source='security.live_close_price')
    performance = SecurityPerformanceSerializer(source='security_performance')
    industry_code = serializers.CharField(source='security.industry_code')
    industry_name = serializers.SerializerMethodField()
    is_stock_right = serializers.SerializerMethodField()
    yesterday_price = serializers.SerializerMethodField()

    class Meta:
        model = SecurityAggregation
        fields = [
            'id',
            'name',
            'symbol',
            'last_price',
            'close_price',
            'total_volume',
            'performance',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'industry_code',
            'industry_name',
            'is_stock_right',
            'yesterday_price',
        ]

    def get_industry_name(self, obj) -> str:
        return get_industry_name(obj.security.industry_code)

    def get_is_stock_right(self, obj) -> bool:
        return is_stock_right_security(obj.security)

    def get_yesterday_price(self, obj) -> int:
        return (
            price.get_yesterday_price_of_a_security(obj.security)
            or Security.SECURITY_NOMINAL_PRICE
        )
