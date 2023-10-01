from rest_framework import serializers

from portfolio.models import Portfolio


class PortfolioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ['uuid', 'name', 'created']
        read_only_fields = [
            'uuid',
        ]

    def save(self, **kwargs):
        return super().save(portfolio_manager=self.context['request'].user)
