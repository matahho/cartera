from django.utils.translation import gettext_lazy as _
from rest_framework import serializers
from rest_framework.exceptions import ValidationError

from actions.option_settlements.models import OptionSettlement
from actions.serializers import ManualActionWithMeetingSideEffectModelSerializer
from portfolios.serializers_utils import CurrentPortfolioDefault
from securities.api.v1.serializers import SecurityMinimalSerializer
from securities.models import Security


class LongOptionSettlementCreateSerializer(
    ManualActionWithMeetingSideEffectModelSerializer
):
    position_volume_coefficient = 1
    security_id = serializers.CharField(write_only=True)
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    security = SecurityMinimalSerializer(read_only=True)
    dismissed_volume = serializers.IntegerField(min_value=0)
    cash_settlement_volume = serializers.IntegerField(min_value=0)
    physical_settlement_volume = serializers.IntegerField(min_value=0)
    defaulted_volume = serializers.IntegerField(min_value=0, required=False, default=0)

    class Meta:
        model = OptionSettlement
        fields = (
            'security',
            'portfolio',
            'security_id',
            'underlying_asset_price',
            'dismissed_volume',
            'cash_settlement_volume',
            'physical_settlement_volume',
            'defaulted_volume',
            'datetime',
        )

    def create(self, validated_data):
        option = validated_data.pop('security_id')
        validated_data['security'] = option
        validated_data['strike_price'] = option.option_detail.strike_price
        validated_data['underlying_asset'] = option.option_detail.underlying_asset
        validated_data['contract_size'] = option.option_detail.contract_size
        validated_data['option_type'] = option.option_detail.option_type
        validated_data['dismissed_volume'] *= self.position_volume_coefficient
        validated_data['cash_settlement_volume'] *= self.position_volume_coefficient
        validated_data['physical_settlement_volume'] *= self.position_volume_coefficient
        validated_data['defaulted_volume'] *= self.position_volume_coefficient
        return super().create(validated_data)

    def validate_security_id(self, value):
        security = (
            Security.objects.filter(enigma_id=value)
            .select_related('option_detail', 'option_detail__underlying_asset')
            .first()
        )
        if not security:
            raise ValidationError(_('Security does not exist'))

        return security


class ShortOptionSettlementCreateSerializer(LongOptionSettlementCreateSerializer):
    position_volume_coefficient = -1

    class Meta(LongOptionSettlementCreateSerializer.Meta):
        pass
