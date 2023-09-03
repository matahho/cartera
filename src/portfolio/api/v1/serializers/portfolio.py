from rest_framework import serializers

from portfolio.models import Portfolio


class PortfolioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ['id', 'name', ]
        read_only_fields = ['id', ]

    def save(self, **kwargs):
        return super().save(portfolio_manager=self.context['request'].user)
