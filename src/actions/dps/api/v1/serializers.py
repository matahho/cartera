from rest_framework import serializers

from actions.dps.models import DPS
from actions.serializers import ManualActionModelSerializer
from securities.api.v1.serializers import SecurityMinimalSerializer


class DPSSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    security = SecurityMinimalSerializer(read_only=True)
    share_count = serializers.IntegerField(source='get_dynamic_share_count')

    class Meta:
        model = DPS
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )
