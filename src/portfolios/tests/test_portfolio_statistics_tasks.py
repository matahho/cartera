import datetime
from unittest import mock

import pytest

from portfolios.models import PortfolioStatistics
from portfolios.tasks import (
    calculate_portfolio_statistics_task,
    update_all_portfolio_statistics,
)
from securities.models import SecurityChange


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

    @pytest.mark.django_db()
    def test_portfolioWithSecurities_portfolioStatisticsTaskRanTwice_statisticsUpdatedCorrectly(
        self, portfolio_with_change_data, dummy_action, securities
    ):
        calculate_portfolio_statistics_task.run(portfolio_with_change_data.id)
        statistics = PortfolioStatistics.objects.first()
        assert statistics.nav_per_unit == 100
        assert statistics.aum == 1000 * 100
        assert statistics.units == 1000

        SecurityChange.objects.create(
            portfolio=portfolio_with_change_data,
            action=dummy_action,
            datetime=datetime.datetime(2023, 1, 1, 13, 00, 00),
            volume_change=500,
            is_tradable=True,
            security=securities[0],
        )

        calculate_portfolio_statistics_task.run(portfolio_with_change_data.id)
        statistics = PortfolioStatistics.objects.first()
        assert statistics.nav_per_unit == 150
        assert statistics.aum == 1000 * 150
        assert statistics.units == 1000

    @pytest.mark.django_db()
    @mock.patch(
        'portfolios.tasks.portfolio_statistics.calculate_portfolio_statistics_task.delay'
    )
    def test_portfoliosExists_updateAllPortfoliosTaskRun_allPortfolioTasksRun(
        self, mocked_task, portfolios
    ):
        update_all_portfolio_statistics.run()
        mocked_task.assert_has_calls(
            [mock.call(portfolio.id) for portfolio in portfolios], any_order=True
        )
