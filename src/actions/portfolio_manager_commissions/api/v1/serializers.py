from rest_framework import serializers

from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from actions.serializers import ManualActionModelSerializer
from portfolios.serializers_utils import CurrentPortfolioDefault


class PortfolioManagerCommissionSerializer(ManualActionModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = PortfolioManagerCommission
        fields = (
            'amount',
            'uuid',
            'datetime',
            'portfolio',
            'portfolio_manager_description',
        )

        read_only_fields = [
            'uuid',
        ]
