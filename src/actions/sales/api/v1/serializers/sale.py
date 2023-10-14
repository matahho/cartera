from rest_framework import serializers

from actions.sales.models import Sale


class SaleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Sale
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
