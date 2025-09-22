from rest_framework import serializers

from actions.serializers import ManualActionModelSerializer
from actions.receivable_transfers.models import ReceivableTransfer
from securities.api.v1.serializers import SecurityMinimalSerializer


class ReceivableTransferSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = ReceivableTransfer
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )
