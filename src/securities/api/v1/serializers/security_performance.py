import datetime

from rest_framework import serializers
from rest_framework_dataclasses.serializers import DataclassSerializer

from securities.security_performance import SecurityPerformance


class SecurityPerformanceSerializer(DataclassSerializer):
    sold_volume_since_start = serializers.IntegerField(
        source='sold_volume_since_first_action'
    )
    sold_value_since_start = serializers.IntegerField(
        source='sold_value_since_first_action'
    )

    class Meta:
        dataclass = SecurityPerformance
        fields = [
            'total_volume',
            'close_price',
            'yesterday_price',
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
            'dps',
            'total_profit_percentage',
        ]


class SecurityPerformanceForVolumeTrendSerializer(SecurityPerformanceSerializer):
    datetime = serializers.DateTimeField(source='target_datetime')

    class Meta(SecurityPerformanceSerializer.Meta):
        fields = ['datetime'] + SecurityPerformanceSerializer.Meta.fields


class SecurityPerformanceForValueTrendSerializer(SecurityPerformanceSerializer):
    date = serializers.SerializerMethodField()

    def get_date(self, obj) -> datetime.date:
        return serializers.DateField().to_representation(obj.target_datetime.date())

    class Meta(SecurityPerformanceSerializer.Meta):
        fields = [
            'date',
            'total_tradable_volume',
            'total_non_tradable_volume',
        ] + SecurityPerformanceSerializer.Meta.fields
