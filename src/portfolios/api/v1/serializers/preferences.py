from rest_framework import serializers

from portfolios.models.preferences import PortfolioPreferencesLog
from portfolios.serializers_utils import CurrentPortfolioDefault


class PortfolioPreferencesSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = PortfolioPreferencesLog
        fields = [
            'stock_sale_commission_rate',
            'interest_rate',
            'return_rate_formula',
            'portfolio',
        ]
