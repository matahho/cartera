from django.db import transaction
from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.buys.models import Buy
from actions.underwrites.utils import reapply_underwrites_side_effect
from actions.serializers import (
    ManualActionWithMeetingSideEffectModelSerializer,
)
from commissions.api.v1.serializers.commission_breakdown import (
    TradeCommissionAmountBreakdownForSwaggerSerializer,
)
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class BuyCreateSerializer(ManualActionWithMeetingSideEffectModelSerializer):
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    security = SecurityMinimalSerializer(read_only=True)
    commissions = serializers.SerializerMethodField(method_name='get_commissions')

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
            'commissions',
            'cashback_amount',
        ]

        read_only_fields = [
            'uuid',
        ]

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

    def create(self, validated_data):
        with transaction.atomic():
            instance = super().create(validated_data)
            reapply_underwrites_side_effect(instance)
            return instance

    @extend_schema_field(TradeCommissionAmountBreakdownForSwaggerSerializer)
    def get_commissions(self, obj: Buy):
        amount_breakdown = obj.retrieve_commission_amount_breakdown_from_db()
        return {
            commission_name: abs(commission_amount)
            for commission_name, commission_amount in amount_breakdown.items()
        }


class BuyUpdateSerializer(ManualActionWithMeetingSideEffectModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)
    commissions = serializers.SerializerMethodField(method_name='get_commissions')

    class Meta:
        model = Buy
        fields = [
            'uuid',
            'inoperative_price',
            'total_value',
            'volume',
            'datetime',
            'security',
            'commissions',
        ]
        read_only_fields = ['uuid']

    def update(self, instance: Buy, validated_data):
        with transaction.atomic():
            instance = super().update(instance, validated_data)
            reapply_underwrites_side_effect(instance)
            return instance

    @extend_schema_field(TradeCommissionAmountBreakdownForSwaggerSerializer)
    def get_commissions(self, obj: Buy):
        amount_breakdown = obj.retrieve_commission_amount_breakdown_from_db()
        return {
            commission_name: abs(commission_amount)
            for commission_name, commission_amount in amount_breakdown.items()
        }
