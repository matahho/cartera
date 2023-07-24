from rest_framework import serializers
from portfolio.models import Portfolio


class PortfolioSerializer(serializers.ModelSerializer):
    class Meta:
        model = Portfolio
        fields = ['id', 'name', 'balance', 'units']
        read_only_fields = ['id', 'balance', 'units']

    def save(self, **kwargs):
        return super().save(user_id=self.context['request'].user.id)
