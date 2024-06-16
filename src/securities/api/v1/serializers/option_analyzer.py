from rest_framework import serializers

from portfolios.api.v1.serializers import PortfolioMinimalSerializer
from securities import utils as security_utils
from securities.utils import OptionTypeChoice


class OptionAnalyzerSerializer(serializers.Serializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    option_type = serializers.SerializerMethodField()
    volume = serializers.IntegerField()
    cost = serializers.IntegerField()
    cost_per_share = serializers.SerializerMethodField()
    value = serializers.IntegerField()

    class Meta:
        fields = [
            'security',
            'option_type',
            'cost',
            'volume',
            'value',
            'cost_per_share',
        ]

    def get_option_type(self, obj) -> OptionTypeChoice:
        return security_utils.get_option_type(obj.security)

    def get_cost_per_share(self, obj):
        return obj.cost / obj.volume if obj.volume else 0


class OptionAnalyzerWithPortfolioSerializer(OptionAnalyzerSerializer):
    portfolio = PortfolioMinimalSerializer()

    class Meta(OptionAnalyzerSerializer.Meta):
        fields = OptionAnalyzerSerializer.Meta.fields + [
            'portfolio',
        ]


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

    class Meta(OptionAnalyzerSerializer.Meta):
        fields = OptionAnalyzerSerializer.Meta.fields + ['children']
