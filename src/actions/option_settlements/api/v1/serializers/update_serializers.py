from rest_framework import serializers

from actions.option_settlements.models import OptionSettlement
from actions.serializers import ManualActionWithMeetingSideEffectModelSerializer


class LongOptionSettlementUpdateSerializer(
    ManualActionWithMeetingSideEffectModelSerializer
):
    dismissed_volume = serializers.IntegerField(min_value=0)
    cash_settlement_volume = serializers.IntegerField(min_value=0)
    physical_settlement_volume = serializers.IntegerField(min_value=0)
    defaulted_volume = serializers.IntegerField(min_value=0, required=False, default=0)

    class Meta:
        model = OptionSettlement
        fields = (
            'underlying_asset_price',
            'dismissed_volume',
            'cash_settlement_volume',
            'physical_settlement_volume',
            'defaulted_volume',
            'datetime',
        )


class ShortOptionSettlementUpdateSerializer(
    ManualActionWithMeetingSideEffectModelSerializer
):
    dismissed_volume = serializers.IntegerField(min_value=0)
    cash_settlement_volume = serializers.IntegerField(min_value=0)
    physical_settlement_volume = serializers.IntegerField(min_value=0)
    defaulted_volume = serializers.IntegerField(min_value=0, required=False, default=0)

    class Meta:
        model = OptionSettlement
        fields = (
            'underlying_asset_price',
            'dismissed_volume',
            'cash_settlement_volume',
            'physical_settlement_volume',
            'defaulted_volume',
            'datetime',
        )

    def validate_dismissed_volume(self, val):
        return val * -1

    def validate_cash_settlement_volume(self, val):
        return val * -1

    def validate_physical_settlement_volume(self, val):
        return val * -1

    def validate_defaulted_volume(self, val):
        return val * -1
