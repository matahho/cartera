from rest_framework import serializers

from brokers.api.v1.serializers.broker import BrokerSerializer
from brokers.models import Broker
from commissions.cashbacks.models import Cashback
from portfolios.serializers_utils import CurrentPortfolioDefault


class CashbackSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    id = serializers.UUIDField(read_only=True, source='uuid')
    broker = BrokerSerializer(read_only=True)
    broker_id = serializers.PrimaryKeyRelatedField(
        queryset=Broker.objects.all(), source='broker', write_only=True
    )

    class Meta:
        model = Cashback
        fields = [
            'id',
            'start_date',
            'end_date',
            'cashback_rate',
            'portfolio',
            'broker_id',
            'broker',
        ]
        read_only_fields = ['id', 'broker']
        write_only_fields = ['broker_id']
