import pytest

from portfolio.models import PortfolioStatistics
from portfolio.tasks import CalculatePortfolioStatisticsTask


class TestPortfolioStatisticsTasks:
    @pytest.mark.django_db()
    def test_portfolioWithSecurities_portfolioStatisticsTaskRan_statisticsCalcualtedCorrectly(
        self, portfolio_with_change_data
    ):
        CalculatePortfolioStatisticsTask().run(portfolio_with_change_data)
        statistics = PortfolioStatistics.objects.first()
        assert statistics.nav_per_unit == 100
        assert statistics.aum == 500 * 100
        assert statistics.units == 1000
        assert statistics.return_rate == 0
