from rest_framework import serializers
from django.utils.translation import gettext_lazy as _
from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration
from actions.serializers import (
    ManualActionModelSerializer,
    ManualActionWithMeetingSideEffectModelSerializer,
)
from securities.api.v1.serializers import SecurityMinimalSerializer


class CapitalRaiseSerializer(ManualActionModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)
    owned_shares_count_before_raise = serializers.IntegerField(
        read_only=True,
    )

    class Meta:
        model = CapitalRaise
        fields = (
            'security',
            'owned_shares_count_before_raise',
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

    def validate_issued_stock_rights(self, value):
        if value and self.instance.stock_right_security is None:
            raise serializers.ValidationError(
                _('Issued stock rights cannot be set without stock right security.')
            )
        return value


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
