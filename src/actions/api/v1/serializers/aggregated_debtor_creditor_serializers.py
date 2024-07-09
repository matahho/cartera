from django.db.models import Sum
from rest_framework import serializers

from balance.models import BalanceChange
from portfolios.models.portfolio import Portfolio


class AggregatedDebtorCreditorSerializer(serializers.ModelSerializer):
    debtor = serializers.SerializerMethodField()
    creditor = serializers.SerializerMethodField()
    remaining_balance = serializers.SerializerMethodField()

    class Meta:
        model = Portfolio
        fields = [
            'debtor',
            'creditor',
            'remaining_balance',
        ]

    def get_debtor(self, obj: Portfolio):
        debtor_balance = (
            BalanceChange.objects.filter(
                portfolio__uuid=obj.uuid, change_amount__gt=0
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )
        return debtor_balance

    def get_creditor(self, obj: Portfolio):
        creator_balance = (
            BalanceChange.objects.filter(
                portfolio__uuid=obj.uuid, change_amount__lte=0
            ).aggregate(Sum('change_amount'))['change_amount__sum']
            or 0
        )
        return abs(creator_balance)

    def get_remaining_balance(self, obj: Portfolio):
        remaining_balance = (
            BalanceChange.objects.filter(
                portfolio__uuid=obj.uuid,
            ).aggregate(
                Sum('change_amount')
            )['change_amount__sum']
            or 0
        )
        return remaining_balance
