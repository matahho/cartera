from securities.api.v1.serializers import SecurityMinimalSerializer
from rest_framework import serializers


class KardexEntrySerializer(serializers.Serializer):
    security = SecurityMinimalSerializer()
    start_date = serializers.DateField()
    end_date = serializers.DateField()

    start_volume = serializers.IntegerField()
    start_cost = serializers.IntegerField()
    start_dps = serializers.IntegerField()

    bought_volume = serializers.IntegerField()
    bought_value = serializers.IntegerField()

    sold_volume = serializers.IntegerField()
    sold_value = serializers.IntegerField()
    sold_cost = serializers.IntegerField()

    bonus_shares = serializers.IntegerField()
    received_stock_rights = serializers.IntegerField()
    bought_stock_rights = serializers.IntegerField()

    end_volume = serializers.IntegerField()
    end_cost = serializers.IntegerField()

    sale_net_pnl = serializers.IntegerField()

    dps = serializers.IntegerField()
    checked_out_dps = serializers.IntegerField()
    not_checked_out_dps = serializers.IntegerField()

    unrealized_pnl = serializers.IntegerField()
    realized_pnl = serializers.IntegerField()
    total_pnl = serializers.IntegerField()
    start_gross_value = serializers.IntegerField()
    start_net_value = serializers.IntegerField()

    end_gross_value = serializers.IntegerField()
    end_net_value = serializers.IntegerField()
    end_break_even_price = serializers.IntegerField()


class KardexRequestSerializer(serializers.Serializer):
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    security_ids = serializers.ListField(child=serializers.CharField(), min_length=1)
