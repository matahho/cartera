from rest_framework import serializers
from brokers.models import Broker
from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.serializers_utils import CurrentPortfolioDefault


class PortfolioPreferencesSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())
    default_broker_id = serializers.SlugRelatedField(
        slug_field='uuid',
        queryset=Broker.objects.all(),
        source='default_broker',
        required=True,
        error_messages={'does_not_exist': 'Not Found.'},
    )

    class Meta:
        model = PortfolioPreferencesLog
        fields = [
            'interest_rate',
            'return_rate_formula',
            'portfolio',
            'default_broker_id',
        ]
