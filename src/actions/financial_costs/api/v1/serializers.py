from rest_framework import serializers

from actions.financial_costs.models import FinancialCost
from portfolios.serializers_utils import CurrentPortfolioDefault


class FinancialCostSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = FinancialCost
        fields = (
            'amount',
            'uuid',
            'datetime',
            'portfolio',
        )

        read_only_fields = [
            'uuid',
        ]
