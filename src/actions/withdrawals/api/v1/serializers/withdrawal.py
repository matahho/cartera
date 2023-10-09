from rest_framework import serializers

from actions.withdrawals.models import Withdrawal


class WithdrawalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Withdrawal
        fields = [
            'uuid',
            'redemption_nav_per_unit',
            'redeemed_units',
            'datetime',
        ]
        read_only_fields = [
            'uuid',
        ]

    def save(self, **kwargs):
        super().save(portfolio=self.context['request'].portfolio)
