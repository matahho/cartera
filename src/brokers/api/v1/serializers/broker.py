from rest_framework import serializers

from brokers.models import Broker


class BrokerSerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='uuid')

    class Meta:
        model = Broker
        fields = ['csd_code', 'id', 'name', 'oms']

        read_only_fields = ['id', 'name', 'csd_code', 'oms']
