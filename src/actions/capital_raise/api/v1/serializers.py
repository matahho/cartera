from rest_framework import serializers

from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.serializers import (
    ManualActionModelSerializer,
    ManualActionWithMeetingSideEffectModelSerializer,
)
from securities.api.v1.serializers import SecurityMinimalSerializer


class CapitalRaiseSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    stock_right_security_id = serializers.CharField(
        source='stock_right_security.enigma_id', write_only=True
    )
    security = SecurityMinimalSerializer(read_only=True)
    stock_right_security = SecurityMinimalSerializer(read_only=True)
    owned_shares_count_before_raise = serializers.IntegerField(
        read_only=True,
    )

    class Meta:
        model = CapitalRaise
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
            'issued_stock_rights',
            'issued_bonus_shares',
        )


class CapitalRaiseUpdateSerializer(ManualActionWithMeetingSideEffectModelSerializer):
    class Meta:
        model = CapitalRaise
        fields = (
            'issued_stock_rights',
            'issued_bonus_shares',
        )


class CapitalRaiseRegistrationSerializer(ManualActionModelSerializer):
    security_id = serializers.CharField(source='security.enigma_id', write_only=True)
    security = SecurityMinimalSerializer(read_only=True)
    registered_bonus_shares_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = CapitalRaiseRegistration
        exclude = (
            'created',
            'modified',
            'portfolio',
            'id',
            'tracing_number',
            'actor',
        )
