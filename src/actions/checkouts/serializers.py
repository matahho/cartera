from rest_framework import serializers

from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal
from actions.serializers import ManualActionModelSerializer
from securities.api.v1.serializers import SecurityMinimalSerializer


class CheckoutAndDepositSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = CheckoutAndDeposit
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )


class CheckoutAndWithdrawalSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = CheckoutAndWithdrawal
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )
