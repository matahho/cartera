from rest_framework import serializers

from transactions.models import InterestWage


class InterestWageSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterestWage
        fields = (
            'id',
            'date',
            'portfolio',
            'transaction_type',
            'value',
        )
        read_only_fields = ('id',)


class UpdateInterestWageSerializer(serializers.ModelSerializer):
    class Meta:
        model = InterestWage
        fields = (
            'id',
            'date',
            'portfolio',
            'transaction_type',
            'value',
        )
        read_only_fields = ('id', 'portfolio', 'transaction_type')

