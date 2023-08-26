from django.utils.translation import gettext_lazy as _

from rest_framework import serializers

from transactions.models import Trade
from transactions.models import Cash


class TradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trade
        fields = (
            'id',
            'date',
            'portfolio',
            'transaction_type',
            'price',
            'volume',
            'security_id',
        )
        read_only_fields = ('id',)

    def validate(self, attrs):
        if not Cash.objects.deposit_exists_earlier(attrs.get('date')):
            raise serializers.ValidationError(
                _('Please enter a deposit transaction as the earliest transaction')
            )

        return super().validate(attrs)


class UpdateTradeSerializer(serializers.ModelSerializer):
    class Meta:
        model = Trade
        fields = (
            'id',
            'date',
            'portfolio',
            'transaction_type',
            'price',
            'volume',
            'security_id',
        )
        read_only_fields = ('id', 'portfolio', 'transaction_type')
