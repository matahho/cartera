from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.security_withdrawals.models import SecurityWithdrawal
from actions.serializers import (
    ManualActionModelSerializer,
    ManualActionWithMeetingSideEffectModelSerializer,
)
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class SecurityWithdrawalCreateSerializer(
    ManualActionWithMeetingSideEffectModelSerializer
):
    security = SecurityMinimalSerializer(read_only=True)
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = SecurityWithdrawal
        fields = [
            'portfolio',
            'security_id',
            'datetime',
            'security',
            'withdrawal_volume',
            'withdrawal_price',
            'redemption_nav_per_unit',
        ]
        read_only_fields = [
            'uuid',
        ]

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id


class SecurityWithdrawalUpdateSerializer(ManualActionModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = SecurityWithdrawal
        fields = [
            'portfolio',
            'datetime',
            'security',
            'withdrawal_volume',
            'withdrawal_price',
            'redemption_nav_per_unit',
        ]
        read_only_fields = [
            'uuid',
        ]
