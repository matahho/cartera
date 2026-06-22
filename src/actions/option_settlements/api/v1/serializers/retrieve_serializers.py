from rest_framework import serializers

from actions.option_settlements.models import OptionSettlement
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models.option_details import OptionPositionChoices


class OptionSettlementRetrieveSerializer(serializers.ModelSerializer):
    position = serializers.SerializerMethodField()
    dismissed_volume = serializers.SerializerMethodField()
    cash_settlement_volume = serializers.SerializerMethodField()
    physical_settlement_volume = serializers.SerializerMethodField()
    defaulted_volume = serializers.SerializerMethodField()
    security = SecurityMinimalSerializer(read_only=True)
    underlying_asset = SecurityMinimalSerializer(read_only=True)
    commissions = serializers.SerializerMethodField()

    class Meta:
        model = OptionSettlement
        fields = (
            'option_type',
            'security',
            'underlying_asset',
            'strike_price',
            'contract_size',
            'underlying_asset_price',
            'dismissed_volume',
            'cash_settlement_volume',
            'physical_settlement_volume',
            'defaulted_volume',
            'position',
            'commissions',
        )

    def get_position(self, obj: OptionSettlement) -> OptionPositionChoices.choices:
        total_volume = (
            obj.dismissed_volume
            + obj.physical_settlement_volume
            + obj.cash_settlement_volume
            + obj.defaulted_volume
        )
        if total_volume < 0:
            return OptionPositionChoices.Short
        return OptionPositionChoices.Long

    def get_dismissed_volume(self, obj):
        return abs(obj.dismissed_volume)

    def get_cash_settlement_volume(self, obj):
        return abs(obj.cash_settlement_volume)

    def get_physical_settlement_volume(self, obj):
        return abs(obj.physical_settlement_volume)

    def get_defaulted_volume(self, obj):
        return abs(obj.defaulted_volume)

    def get_commissions(self, obj):
        return {
            'settlement_commission_amount': abs(obj.settlement_commission_amount),
            'settlement_commission_rate': obj.settlement_commission_rate,
            'defaulted_penalty_amount': obj.defaulted_penalty_amount,
            'defaulted_penalty_rate': obj.defaulted_penalty_rate,
        }
