from rest_framework import serializers

from securities.models import SecurityPerformance, SecurityAggregation


class SecurityPerformanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityPerformance
        fields = [
            'cost',
            'sold_volume',
            'value',
            'value_minus_commission',
            'cost_per_share',
            'today_profit',
            'break_even_price',
            'held_security_profit',
            'profit_from_held_securities_percentage',
            'sold_value_minus_commission',
            'profit_from_sold_securities',
        ]


class SecuritySerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    last_price = serializers.IntegerField(source='security.live_last_price')
    close_price = serializers.IntegerField(source='security.live_close_price')
    performance = SecurityPerformanceSerializer(source='security_performance')
    industry_code = serializers.CharField(source='security.industry_code')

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
        ]
