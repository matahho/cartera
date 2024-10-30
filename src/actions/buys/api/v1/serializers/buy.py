from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.buys.models import Buy
from actions.serializers import (
    ManualActionModelSerializer,
    ManualActionWithMeetingSideEffectModelSerializer,
)
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class BuyCreateSerializer(ManualActionWithMeetingSideEffectModelSerializer):
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = Buy
        fields = [
            'portfolio',
            'inoperative_price',
            'total_value',
            'volume',
            'security_id',
            'datetime',
            'security',
        ]
        read_only_fields = [
            'uuid',
        ]

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id


class BuyUpdateSerializer(ManualActionModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)

    class Meta:
        model = Buy
        fields = [
            'uuid',
            'inoperative_price',
            'total_value',
            'volume',
            'datetime',
            'security',
        ]
        read_only_fields = ['uuid']
