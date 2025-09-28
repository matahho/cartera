from rest_framework import serializers

from actions.serializers import ManualActionModelSerializer
from actions.receivable_transfers.models import ReceivableTransfer
from securities.api.v1.serializers import SecurityMinimalSerializer
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.utils import validate_security_id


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


class ReceivableTransferCreateSerializer(ManualActionModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = ReceivableTransfer
        fields = (
            'uuid',
            'total_receivable_volume',
            'total_receivable_amount',
            'security',
            'datetime',
            'security_id',
            'payday',
            'portfolio',
        )
        read_only_fields = [
            'uuid',
        ]

    def validate_security_id(self, value):
        security = validate_security_id(value)
        return security.id


class ReceivableTransferUpdateSerializer(ManualActionModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = ReceivableTransfer
        fields = (
            'uuid',
            'total_receivable_volume',
            'total_receivable_amount',
            'security',
            'datetime',
            'payday',
        )
        read_only_fields = [
            'uuid',
        ]
