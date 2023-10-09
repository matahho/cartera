from rest_framework import serializers

from actions.deposits.models import Deposit


class DepositSerializer(serializers.ModelSerializer):
    class Meta:
        model = Deposit
        fields = [
            'uuid',
            'issuance_nav_per_unit',
            'issued_units',
            'datetime',
        ]
        read_only_fields = [
            'uuid',
        ]

    def save(self, **kwargs):
        super().save(portfolio=self.context['request'].portfolio)
