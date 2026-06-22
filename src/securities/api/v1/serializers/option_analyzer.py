from typing import Literal

from rest_framework import serializers
from rest_framework_dataclasses.serializers import DataclassSerializer

from portfolios.api.v1.serializers import PortfolioMinimalSerializer
from securities import utils as security_utils
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models.fund_details import FundTypeChoices, FundDetail
from securities.models.option_details import OptionTypeChoices, OptionPositionChoices
from securities.security_performance import SecurityPerformance


class OptionUnderlyingAssetMinimalSerializer(SecurityMinimalSerializer):
    fund_type = serializers.SerializerMethodField()

    class Meta(SecurityMinimalSerializer.Meta):
        fields = SecurityMinimalSerializer.Meta.fields + [
            'fund_type',
        ]

    def get_fund_type(self, obj) -> Literal[FundTypeChoices.values + [None]]:
        try:
            return obj.fund_detail.fund_type
        except FundDetail.DoesNotExist:
            return None


class OptionSecurityPerformanceSerializer(DataclassSerializer):
    id = serializers.CharField(source='security_with_trade_market.enigma_id')
    name = serializers.CharField(source='security_with_trade_market.name')
    symbol = serializers.CharField(source='security_with_trade_market.symbol')
    option_type = serializers.SerializerMethodField()
    volume = serializers.IntegerField(source='total_volume')
    cost = serializers.IntegerField()
    cost_per_share = serializers.SerializerMethodField()
    value = serializers.IntegerField()
    position = serializers.SerializerMethodField()
    strike_price = serializers.SerializerMethodField()
    expiration_date = serializers.SerializerMethodField()
    underlying_asset = OptionUnderlyingAssetMinimalSerializer(
        source='security_with_trade_market.option_detail.underlying_asset'
    )

    class Meta:
        fields = [
            'id',
            'name',
            'symbol',
            'option_type',
            'volume',
            'cost',
            'cost_per_share',
            'value',
            'position',
            'strike_price',
            'expiration_date',
            'underlying_asset',
            'close_price',
        ]
        dataclass = SecurityPerformance

    def get_option_type(self, obj) -> Literal[OptionTypeChoices.values]:
        return security_utils.get_option_type(obj.security_with_trade_market)

    def get_cost_per_share(self, obj):
        return obj.cost / obj.total_volume if obj.total_volume else 0

    def get_position(self, obj) -> Literal[OptionPositionChoices.values]:
        if obj.total_volume < 0:
            return OptionPositionChoices.Short
        return OptionPositionChoices.Long

    def get_strike_price(self, obj):
        return obj.security_with_trade_market.option_detail.strike_price

    def get_expiration_date(self, obj):
        return obj.security_with_trade_market.option_detail.expiration_date

    def get_security(self, obj):
        return SecurityMinimalSerializer(obj.security_with_trade_market).data


class OptionSecurityPerformanceWithPortfolioSerializer(
    OptionSecurityPerformanceSerializer
):
    portfolio = serializers.SerializerMethodField()

    class Meta(OptionSecurityPerformanceSerializer.Meta):
        fields = OptionSecurityPerformanceSerializer.Meta.fields + [
            'portfolio',
        ]

    def get_portfolio(self, obj) -> PortfolioMinimalSerializer:
        portfolio = getattr(obj, 'portfolio', None)
        if not portfolio:
            return {}
        serializer = PortfolioMinimalSerializer(portfolio)
        return serializer.data


class OptionForPortfolioManagerSerializer(OptionSecurityPerformanceSerializer):
    children = OptionSecurityPerformanceWithPortfolioSerializer(
        many=True,
        source='analyzers',
        read_only=True,
    )
    id = serializers.CharField(source='security_with_trade_market.enigma_id')
    name = serializers.CharField(source='security_with_trade_market.name')
    symbol = serializers.CharField(source='security_with_trade_market.symbol')
    volume = serializers.IntegerField(source='aggregated_performance.total_volume')
    cost = serializers.IntegerField(source='aggregated_performance.cost')
    cost_per_share = serializers.IntegerField(
        source='aggregated_performance.cost_per_share'
    )
    value = serializers.IntegerField(source='aggregated_performance.value')
    strike_price = serializers.SerializerMethodField()
    expiration_date = serializers.SerializerMethodField()

    class Meta(OptionSecurityPerformanceSerializer.Meta):
        fields = OptionSecurityPerformanceSerializer.Meta.fields + ['children']

    def get_position(self, obj) -> OptionPositionChoices.choices:
        if obj.aggregated_performance.total_volume < 0:
            return OptionPositionChoices.Short
        return OptionPositionChoices.Long

    def get_strike_price(self, obj):
        return obj.security_with_trade_market.option_detail.strike_price

    def get_expiration_date(self, obj):
        return obj.security_with_trade_market.option_detail.expiration_date
