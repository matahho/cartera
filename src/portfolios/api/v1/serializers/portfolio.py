from rest_framework import serializers
from rest_framework.fields import CurrentUserDefault
from rest_framework.validators import UniqueTogetherValidator

from portfolios.api.v1.serializers.portfolio_statistics import (
    PortfolioStatisticsMinimalSerializer,
)
from portfolios.models import Portfolio


class PortfolioMinimalSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ('uuid', 'name')


class PortfolioSerializer(serializers.ModelSerializer):
    portfolio_manager = serializers.HiddenField(
        default=CurrentUserDefault(),
    )
    statistics = PortfolioStatisticsMinimalSerializer(
        source='statistics.last', read_only=True
    )

    class Meta:
        model = Portfolio
        fields = [
            'uuid',
            'name',
            'portfolio_manager',
            'statistics',
            'status',
            'bourse_code',
        ]
        read_only_fields = [
            'uuid',
        ]
        validators = [
            UniqueTogetherValidator(
                queryset=Portfolio.objects.all(),
                fields=['name', 'portfolio_manager'],
            )
        ]
