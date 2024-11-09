from rest_framework import serializers

from actions.income.models import Income
from actions.serializers import ManualActionModelSerializer
from portfolios.serializers_utils import CurrentPortfolioDefault


class IncomeSerializer(ManualActionModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = Income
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
