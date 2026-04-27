from rest_framework import serializers
from rest_framework_dataclasses.serializers import DataclassSerializer

from securities.reports.ptd_trades.ptd_trade_entry import PTDTradeEntry
from securities.reports.ptd_trades.ptd_trades import AggregatePTDTradesChoices


class PTDTradeEntrySerializer(DataclassSerializer):
    class Meta:
        dataclass = PTDTradeEntry
        exclude = ['cost_per_share_before_sale']


class PTDTradeFilterSerializer(serializers.Serializer):
    aggregate_by = serializers.ChoiceField(choices=AggregatePTDTradesChoices.choices)
    security_ids = serializers.ListField()
    start_date = serializers.DateTimeField()
    end_date = serializers.DateTimeField()
