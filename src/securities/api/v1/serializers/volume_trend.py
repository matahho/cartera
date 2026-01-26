from rest_framework import serializers

from securities.api.v1.serializers.security_performance import (
    SecurityPerformanceSerializer,
)
from securities.models.security_performance_with_datetime import (
    SecurityPerformanceWithDateTime,
)


class SecurityPerformanceWithTotalVolumeSerializer(SecurityPerformanceSerializer):
    datetime = serializers.DateTimeField()
    total_volume = serializers.SerializerMethodField()
    close_price = serializers.IntegerField(read_only=True)
    yesterday_price = serializers.IntegerField(read_only=True)

    class Meta(SecurityPerformanceSerializer.Meta):
        model = SecurityPerformanceWithDateTime
        fields = [
            'datetime',
            'total_volume',
            'close_price',
            'yesterday_price',
        ] + SecurityPerformanceSerializer.Meta.fields

    def get_total_volume(self, obj) -> float:
        return (
            obj.security_aggregation.total_tradable_volume
            + obj.security_aggregation.total_non_tradable_volume
        )


class VolumeTrendSerializer(serializers.Serializer):
    volume_change = serializers.IntegerField()
    action_type = serializers.SerializerMethodField()
    performance = serializers.SerializerMethodField()

    class Meta:
        fields = ['volume_change', 'action_type', 'performance']

    def get_action_type(self, obj) -> str:
        return obj['action'].action_type

    def get_performance(self, obj) -> SecurityPerformanceWithTotalVolumeSerializer:
        serializer = SecurityPerformanceWithTotalVolumeSerializer(obj['performance'])
        return serializer.data

    def get_volume_change(self, obj) -> int:
        return obj['volume_change']
