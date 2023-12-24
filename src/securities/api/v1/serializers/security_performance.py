from rest_framework import serializers

from securities.models import SecurityPerformance, SecurityAggregation


class SecurityPerformanceSerializer(serializers.ModelSerializer):
    value = serializers.SerializerMethodField()
    value_minus_commission = serializers.SerializerMethodField()
    cost_per_share = serializers.SerializerMethodField()
    today_profit = serializers.SerializerMethodField()
    break_even_price = serializers.SerializerMethodField()
    held_security_profit = serializers.SerializerMethodField()
    profit_from_aum_percentage = serializers.SerializerMethodField()
    sold_value_minus_commission = serializers.SerializerMethodField()
    profit_from_sold_securities = serializers.SerializerMethodField()

    class Meta:
        model = SecurityPerformance
        fields = [
            'cost',
            'sold_volume',
            'value',
            'value_minus_commission',
            'cost_per_share',
            'today_profit',
            'break_even_price',
            'held_security_profit',
            'profit_from_aum_percentage',
            'sold_value_minus_commission',
            'profit_from_sold_securities',
        ]

    @staticmethod
    def get_value_minus_commission(obj):
        return (
            obj.security_aggregation.total_volume
            * obj.security_aggregation.security.get_live_price()
            * (1 - obj.security_aggregation.security.COMMISSION_RATE)
        )

    def get_value(self, obj):
        return (
            obj.security_aggregation.total_volume
            * obj.security_aggregation.security.get_live_price()
        )

    @staticmethod
    def get_cost_per_share(obj):
        return obj.cost / obj.security_aggregation.total_volume

    def get_today_profit(self, obj):
        return (
            self.get_value(obj)
            - (
                obj.security_aggregation.total_volume
                * obj.security_aggregation.security.yesterday_price
            )
        ) * (1 - obj.security_aggregation.security.COMMISSION_RATE)

    def get_break_even_price(self, obj):
        return self.get_cost_per_share(obj) / (
            1 - obj.security_aggregation.security.COMMISSION_RATE
        )

    def get_held_security_profit(self, obj):
        return self.get_value_minus_commission(obj) - obj.cost

    def get_profit_from_aum_percentage(self, obj):
        return (1 - (self.get_value_minus_commission(obj) / obj.cost)) * 100

    @staticmethod
    def get_sold_value_minus_commission(obj):
        return obj.sold_value * (1 - obj.security_aggregation.security.COMMISSION_RATE)

    def get_profit_from_sold_securities(self, obj):
        return self.get_sold_value_minus_commission(obj) - (
            self.get_cost_per_share(obj) * obj.sold_volume
        )


class SecuritySerializer(serializers.ModelSerializer):
    id = serializers.CharField(source='security.enigma_id')
    name = serializers.CharField(source='security.name')
    symbol = serializers.CharField(source='security.symbol')
    last_price = serializers.IntegerField(source='security.live_last_price')
    close_price = serializers.IntegerField(source='security.live_close_price')
    performance = SecurityPerformanceSerializer(source='security_performance')

    class Meta:
        model = SecurityAggregation
        fields = [
            'id',
            'name',
            'symbol',
            'last_price',
            'close_price',
            'total_volume',
            'performance',
        ]
