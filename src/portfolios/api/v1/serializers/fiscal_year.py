from rest_framework import serializers
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.serializers_utils import CurrentPortfolioDefault


class PortfolioFiscalYearSerializer(serializers.ModelSerializer):
    portfolio = serializers.HiddenField(default=CurrentPortfolioDefault())

    class Meta:
        model = PortfolioFiscalYear
        fields = ['start_date', 'end_date', 'portfolio', 'uuid']
        read_only_fields = ['uuid']
