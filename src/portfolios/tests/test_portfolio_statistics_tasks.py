import pytest

from portfolios.models import PortfolioStatistics
from portfolios.tasks import calculate_portfolio_statistics_task


class TestPortfolioStatisticsTasks:
    @pytest.mark.django_db()
    def test_portfolioWithSecurities_portfolioStatisticsTaskRan_statisticsCalcualtedCorrectly(
        self, portfolio_with_change_data
    ):
        calculate_portfolio_statistics_task.run(portfolio_with_change_data.id)
        statistics = PortfolioStatistics.objects.first()
        assert statistics.nav_per_unit == 100
        assert statistics.aum == 1000 * 100
        assert statistics.units == 1000
        assert statistics.return_rate == 0
