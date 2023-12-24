from rest_framework import serializers

from portfolios.models import PortfolioStatistics
from xtra.market_data import get_market_index_return_for_a_day


class PortfolioPerformanceSerializer(serializers.ModelSerializer):
    market_index_return = serializers.SerializerMethodField()
    twrr = serializers.DecimalField(max_digits=10, decimal_places=2)
    mwrr = serializers.DecimalField(max_digits=10, decimal_places=2)
    monthly_twrr = serializers.DecimalField(max_digits=10, decimal_places=2)
    monthly_mwrr = serializers.DecimalField(max_digits=10, decimal_places=2)
    annual_twrr = serializers.DecimalField(max_digits=10, decimal_places=2)
    annual_mwrr = serializers.DecimalField(max_digits=10, decimal_places=2)

    class Meta:
        model = PortfolioStatistics
        fields = (
            'date',
            'market_index_return',
            'nav_per_unit',
            'aum',
            'twrr',
            'mwrr',
            'monthly_mwrr',
            'monthly_twrr',
            'annual_mwrr',
            'annual_twrr',
        )

    def get_market_index_return(self, obj):
        portfolio_start_date = self._get_portfolio_investment_start_date(obj.portfolio)
        return round(
            get_market_index_return_for_a_day(portfolio_start_date, obj.date), 2
        )

    def _get_portfolio_investment_start_date(self, portfolio):
        first_stat = PortfolioStatistics.objects.filter(portfolio=portfolio).first()
        return first_stat.date if first_stat else portfolio.created
