from rest_framework import serializers

from actions.deposits.models import Deposit
from actions.serializers import ManualActionModelSerializer
from portfolios.serializers_utils import CurrentPortfolioDefault


class DepositSerializer(ManualActionModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = Deposit
        fields = [
            'portfolio',
            'uuid',
            'issuance_nav_per_unit',
            'issued_units',
            'datetime',
        ]
        read_only_fields = [
            'uuid',
        ]
