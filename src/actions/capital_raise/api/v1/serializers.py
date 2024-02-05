from rest_framework import serializers

from actions.capital_raise.models import CapitalRaise


class CapitalRaiseSerializer(serializers.ModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id')
    stock_right_security_id = serializers.CharField(
        source='stock_right_security.enigma_id'
    )

    class Meta:
        model = CapitalRaise
        exclude = (
            'created',
            'modified',
            'security',
            'stock_right_security',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )
