from rest_framework import serializers

from actions.dps.models import DPS


class DPSSerializer(serializers.ModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id')

    class Meta:
        model = DPS
        exclude = (
            'created',
            'modified',
            'security',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )
