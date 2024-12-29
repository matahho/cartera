from rest_framework import serializers
from commissions.models import TradeCommission
from rest_framework.serializers import ModelSerializer


class TradeCommissionDetailSerializer(ModelSerializer):
    class Meta:
        model = TradeCommission
        fields = [
            'trade_type',
            'trade_market',
            'start_date',
            'asset_type',
            'brokers_rate',
            'brokers_cap',
            'bourse_retail_trades_rate',
            'bourse_retail_trades_cap',
            'central_depository_rate',
            'central_depository_cap',
            'IT_management_rate',
            'IT_management_cap',
            'bourse_supervision_rate',
            'bourse_supervision_cap',
            'tax_rate',
        ]


class TradeCommissionListSerializer(ModelSerializer):
    total_rate = serializers.DecimalField(
        source='get_total_rate', max_digits=12, decimal_places=10, read_only=True
    )

    class Meta:
        model = TradeCommission
        fields = [
            'id',
            'trade_type',
            'trade_market',
            'start_date',
            'asset_type',
            'total_rate',
        ]
