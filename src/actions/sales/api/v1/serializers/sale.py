from django.utils.translation import gettext_lazy as _
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.sales.models import Sale
from actions.serializers import (
    ManualActionWithMeetingSideEffectModelSerializer,
)
from commissions.api.v1.serializers.commission_breakdown import (
    TradeCommissionAmountBreakdownForSwaggerSerializer,
)
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class SaleCreateSerializer(ManualActionWithMeetingSideEffectModelSerializer):
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    security = SecurityMinimalSerializer(read_only=True)
    commissions = serializers.SerializerMethodField(method_name='get_commissions')

    class Meta:
        model = Sale
        fields = [
            'uuid',
            'inoperative_price',
            'volume',
            'total_value',
            'security_id',
            'datetime',
            'portfolio',
            'security',
            'commissions',
            'cashback_amount',
        ]

    def validate_security_id(self, value):
        security = Security.objects.filter(enigma_id=value).first()
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security.id

    @extend_schema_field(TradeCommissionAmountBreakdownForSwaggerSerializer)
    def get_commissions(self, obj: Sale):
        amount_breakdown = obj.retrieve_commission_amount_breakdown_from_db()
        return {
            commission_name: abs(commission_amount)
            for commission_name, commission_amount in amount_breakdown.items()
        }


class SaleUpdateSerializer(ManualActionWithMeetingSideEffectModelSerializer):
    security = SecurityMinimalSerializer(read_only=True)
    commissions = serializers.SerializerMethodField(method_name='get_commissions')

    class Meta:
        model = Sale
        fields = [
            'uuid',
            'inoperative_price',
            'volume',
            'total_value',
            'datetime',
            'security',
            'commissions',
        ]
        read_only_fields = ['uuid']

    @extend_schema_field(TradeCommissionAmountBreakdownForSwaggerSerializer)
    def get_commissions(self, obj: Sale):
        amount_breakdown = obj.retrieve_commission_amount_breakdown_from_db()
        return {
            commission_name: abs(commission_amount)
            for commission_name, commission_amount in amount_breakdown.items()
        }
