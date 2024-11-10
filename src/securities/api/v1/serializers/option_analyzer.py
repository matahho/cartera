from rest_framework import serializers

from portfolios.api.v1.serializers import PortfolioMinimalSerializer
from securities import utils as security_utils
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models.option_details import OptionTypeChoices, OptionPositionChoices


class OptionAnalyzerSerializer(serializers.Serializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    option_type = serializers.SerializerMethodField()
    volume = serializers.IntegerField()
    cost = serializers.IntegerField()
    cost_per_share = serializers.SerializerMethodField()
    value = serializers.IntegerField()
    position = serializers.SerializerMethodField()
    strike_price = serializers.SerializerMethodField()
    expiration_date = serializers.SerializerMethodField()
    underlying_asset = SecurityMinimalSerializer(
        source='security.option_detail.underlying_asset'
    )

    class Meta:
        fields = [
            'security',
            'option_type',
            'cost',
            'volume',
            'value',
            'cost_per_share',
            'underlying_asset',
        ]

    def get_option_type(self, obj) -> OptionTypeChoices:
        return security_utils.get_option_type(obj.security)

    def get_cost_per_share(self, obj):
        return obj.cost / obj.volume if obj.volume else 0

    def get_position(self, obj) -> OptionPositionChoices.choices:
        if obj.volume < 0:
            return OptionPositionChoices.Short
        return OptionPositionChoices.Long

    def get_strike_price(self, obj):
        return obj.security.option_detail.strike_price

    def get_expiration_date(self, obj):
        return obj.security.option_detail.expiration_date


class OptionAnalyzerWithPortfolioSerializer(OptionAnalyzerSerializer):
    portfolio = serializers.SerializerMethodField()

    class Meta(OptionAnalyzerSerializer.Meta):
        fields = OptionAnalyzerSerializer.Meta.fields + [
            'portfolio',
        ]

    def get_portfolio(self, obj) -> PortfolioMinimalSerializer:
        if 'portfolio' in obj.filter_kwargs:
            portfolio = obj.filter_kwargs['portfolio']
            serializer = PortfolioMinimalSerializer(portfolio)
            return serializer.data
        return {}


class OptionForPortfolioManagerSerializer(OptionAnalyzerSerializer):
    children = OptionAnalyzerWithPortfolioSerializer(
        many=True,
        source='analyzers',
        read_only=True,
    )
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    volume = serializers.IntegerField(source='aggregated_performance.volume')
    cost = serializers.IntegerField(source='aggregated_performance.cost')
    cost_per_share = serializers.IntegerField(
        source='aggregated_performance.cost_per_share'
    )
    value = serializers.IntegerField(source='aggregated_performance.value')
    strike_price = serializers.SerializerMethodField()
    expiration_date = serializers.SerializerMethodField()

    class Meta(OptionAnalyzerSerializer.Meta):
        fields = OptionAnalyzerSerializer.Meta.fields + ['children']

    def get_position(self, obj) -> OptionPositionChoices.choices:
        if obj.aggregated_performance.volume < 0:
            return OptionPositionChoices.Short
        return OptionPositionChoices.Long

    def get_strike_price(self, obj):
        return obj.security.option_detail.strike_price

    def get_expiration_date(self, obj):
        return obj.security.option_detail.expiration_date
