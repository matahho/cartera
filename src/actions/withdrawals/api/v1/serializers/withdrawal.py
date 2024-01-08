from rest_framework import serializers

from actions.withdrawals.models import Withdrawal
from portfolios.serializers_utils import CurrentPortfolioDefault


class WithdrawalSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = Withdrawal
        fields = [
            'uuid',
            'redemption_nav_per_unit',
            'redeemed_units',
            'datetime',
            'portfolio',
        ]
        read_only_fields = [
            'uuid',
        ]
