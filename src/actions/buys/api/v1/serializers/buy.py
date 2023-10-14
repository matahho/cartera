from rest_framework import serializers

from actions.buys.models import Buy


class BuySerializer(serializers.ModelSerializer):
    class Meta:
        model = Buy
        fields = [
            'uuid',
            'price',
            'volume',
            'security',
            'datetime',
        ]
        read_only_fields = [
            'uuid',
        ]

    def save(self, **kwargs):
        super().save(portfolio=self.context['request'].portfolio)
