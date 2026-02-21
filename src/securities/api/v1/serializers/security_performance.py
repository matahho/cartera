import datetime

from rest_framework import serializers

from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)


class SecurityPerformanceSerializer(serializers.ModelSerializer):
    dps = serializers.ReadOnlyField()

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
            'dps',
            'total_profit_percentage',
        ]


class SecurityPerformanceWithDateAndVolumeSerializer(SecurityPerformanceSerializer):
    date = serializers.SerializerMethodField()
    total_volume = serializers.SerializerMethodField()
    total_tradable_volume = serializers.FloatField(
        read_only=True, source='security_aggregation.total_tradable_volume'
    )
    total_non_tradable_volume = serializers.FloatField(
        read_only=True, source='security_aggregation.total_non_tradable_volume'
    )
    close_price = serializers.IntegerField(read_only=True)
    yesterday_price = serializers.IntegerField(read_only=True)

    class Meta(SecurityPerformanceSerializer.Meta):
        model = SecurityPerformanceWithDateTime
        fields = [
            'date',
            'total_volume',
            'total_tradable_volume',
            'total_non_tradable_volume',
            'close_price',
            'yesterday_price',
        ] + SecurityPerformanceSerializer.Meta.fields

    def get_date(self, obj) -> datetime.date:
        return serializers.DateField().to_representation(obj.datetime.date())

    def get_total_volume(self, obj) -> float:
        return (
            obj.security_aggregation.total_tradable_volume
            + obj.security_aggregation.total_non_tradable_volume
        )
