from rest_framework import serializers
from transactions.models import Cash


class CashSerializer(serializers.ModelSerializer):
    class Meta:
        model = Cash
        fields = ('id', 'date', 'portfolio', 'transaction_type', 'nav', 'unit')
        read_only_fields = ('id',)
