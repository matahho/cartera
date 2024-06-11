from functools import cache

from rest_framework import serializers

from securities import price
from securities import utils as security_utils
from securities.utils import OptionTypeChoice


class OptionAnalyzerSerializer(serializers.Serializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    option_type = serializers.SerializerMethodField()
    volume = serializers.IntegerField()
    cost = serializers.IntegerField()
    cost_per_share = serializers.SerializerMethodField()
    value = serializers.SerializerMethodField()
    close_price = serializers.SerializerMethodField()

    class Meta:
        fields = (
            'security',
            'option_type',
            'cost',
            'volume',
            'close_price',
            'value',
            'cost_per_share',
        )

    def get_option_type(self, obj) -> OptionTypeChoice:
        return security_utils.get_option_type(obj.security)

    @cache
    def get_close_price(self, obj):
        target_date = self.context.get('target_date', None)
        if target_date:
            return price.get_price_of_security_for_a_date(
                obj.security.enigma_id, target_date
            )
        return obj.security.live_close_price

    def get_value(self, obj):
        target_date_price = self.get_close_price(obj)
        return obj.volume * target_date_price

    def get_cost_per_share(self, obj):
        return obj.cost / obj.volume if obj.volume else 0
