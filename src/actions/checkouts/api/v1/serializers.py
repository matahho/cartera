from rest_framework import serializers

from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal
from actions.serializers import ManualActionModelSerializer
from securities.api.v1.serializers import SecurityMinimalSerializer


class CheckoutAndDepositSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    security = SecurityMinimalSerializer(source='receivable.security', read_only=True)
    amount = serializers.IntegerField(source='receivable.get_amount', read_only=True)

    class Meta:
        model = CheckoutAndDeposit
        fields = (
            'security_id',
            'security',
            'uuid',
            'action_type',
            'datetime',
            'amount',
        )


class CheckoutAndWithdrawalSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    security = SecurityMinimalSerializer(source='receivable.security', read_only=True)
    amount = serializers.IntegerField(source='receivable.get_amount', read_only=True)

    class Meta:
        model = CheckoutAndWithdrawal
        fields = (
            'security_id',
            'security',
            'uuid',
            'action_type',
            'datetime',
            'amount',
            'redemption_nav_per_unit',
        )
