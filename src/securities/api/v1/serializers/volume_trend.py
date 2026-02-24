from rest_framework import serializers

from securities.api.v1.serializers.security_performance import (
    SecurityPerformanceForVolumeTrendSerializer,
)


class VolumeTrendSerializer(serializers.Serializer):
    volume_change = serializers.IntegerField()
    action_type = serializers.SerializerMethodField()
    performance = serializers.SerializerMethodField()

    class Meta:
        fields = ['volume_change', 'action_type', 'performance']

    def get_action_type(self, obj) -> str:
        return obj['action'].action_type

    def get_performance(self, obj) -> SecurityPerformanceForVolumeTrendSerializer:
        serializer = SecurityPerformanceForVolumeTrendSerializer(obj['performance'])
        return serializer.data

    def get_volume_change(self, obj) -> int:
        return obj['volume_change']
