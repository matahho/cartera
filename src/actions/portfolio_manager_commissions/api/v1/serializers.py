from rest_framework import serializers

from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from portfolios.serializers_utils import CurrentPortfolioDefault


class PortfolioManagerCommissionSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = PortfolioManagerCommission
        fields = (
            'amount',
            'uuid',
            'datetime',
            'portfolio',
        )

        read_only_fields = [
            'uuid',
        ]
