from rest_framework import serializers

from brokers.models import Broker


class BrokerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Broker
        fields = [
            'csd_code',
            'uuid',
            'name',
        ]

        read_only_fields = [
            'uuid',
            'name',
            'csd_code',
        ]
