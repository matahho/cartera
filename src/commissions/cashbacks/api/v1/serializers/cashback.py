from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils.translation import gettext_lazy as _
from rest_framework import serializers

from brokers.api.v1.serializers.broker import BrokerSerializer
from brokers.models import Broker
from commissions.cashbacks.models import Cashback
from portfolios.serializers_utils import CurrentPortfolioDefault


class CashbackSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    id = serializers.UUIDField(read_only=True, source='uuid')
    broker = BrokerSerializer(read_only=True)
    broker_id = serializers.SlugRelatedField(
        slug_field='uuid',
        queryset=Broker.objects.all(),
        source='broker',
        write_only=True,
        required=True,
        error_messages={'does_not_exist': 'Not Found.'},
    )
    cashback_rate = serializers.DecimalField(
        max_digits=12,
        decimal_places=10,
        validators=[
            MinValueValidator(0, message=_('Cashback rate must be between 0 and 1.')),
            MaxValueValidator(1, message=_('Cashback rate must be between 0 and 1.')),
        ],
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
