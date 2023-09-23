from rest_framework import serializers

from portfolio.models import PortfolioStatistics


class PortfolioStatisticsSerializer(serializers.ModelSerializer):
    class Meta:
        exclude = ('created', 'modified', 'portfolio', 'id')
        model = PortfolioStatistics
