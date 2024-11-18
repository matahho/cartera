from rest_framework import serializers

from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)


class SecurityPerformanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SecurityPerformanceWithDateTime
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
            'sold_value',
            'held_security_profit',
            'total_profit',
            'average_sold_price',
            'sold_volume_since_start',
            'sold_value_since_start',
            'sold_value_minus_commission_since_start',
            'average_sold_price_since_start',
            'total_profit_since_start',
            'profit_from_sold_securities_minus_commission_since_start',
        ]
