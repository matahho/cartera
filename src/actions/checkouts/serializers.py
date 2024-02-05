from rest_framework import serializers

from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal


class CheckoutAndDepositSerializer(serializers.ModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id')

    class Meta:
        model = CheckoutAndDeposit
        exclude = (
            'created',
            'modified',
            'security',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )


class CheckoutAndWithdrawalSerializer(serializers.ModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id')

    class Meta:
        model = CheckoutAndWithdrawal
        exclude = (
            'created',
            'modified',
            'security',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )
