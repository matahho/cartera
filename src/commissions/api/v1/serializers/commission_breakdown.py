from rest_framework import serializers


class TradeCommissionAmountBreakdownForSwaggerSerializer(serializers.Serializer):
    brokers_commission_amount = serializers.IntegerField(read_only=True)
    bourse_retail_trades_commission_amount = serializers.IntegerField(read_only=True)
    central_depository_commission_amount = serializers.IntegerField(read_only=True)
    IT_management_commission_amount = serializers.IntegerField(read_only=True)
    bourse_supervision_commission_amount = serializers.IntegerField(read_only=True)
    rayan_commission_amount = serializers.IntegerField(read_only=True)
    tax_commission_amount = serializers.IntegerField(read_only=True)
