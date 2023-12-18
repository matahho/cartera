from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault
from rest_framework.validators import UniqueTogetherValidator

from portfolio.models import Portfolio


class PortfolioSerializer(serializers.ModelSerializer):
    portfolio_manager = serializers.HiddenField(
        default=CurrentUserDefault(),
    )

    class Meta:
        model = Portfolio
        fields = ['uuid', 'name', 'portfolio_manager']
        read_only_fields = [
            'uuid',
        ]
        validators = [
            UniqueTogetherValidator(
                queryset=Portfolio.objects.all(),
                fields=['name', 'portfolio_manager'],
            )
        ]


class PortfolioDetailedSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = [
            'uuid',
            'name',
        ]
        read_only_fields = [
            'uuid',
        ]
