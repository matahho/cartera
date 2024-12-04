import datetime
from unittest import mock

import pytest
from django.conf import settings

from portfolios.models import PortfolioStatistics
from portfolios.tasks import (
    calculate_today_portfolio_statistics_task,
    update_all_portfolio_statistics,
    calculate_portfolio_statistics_task_for_a_date,
)
from securities.models import SecurityChange


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date', lambda self, x, y: 100
)
class TestPortfolioStatisticsTasks:
    @pytest.mark.django_db()
    def test_portfolioWithSecurities_portfolioStatisticsTaskRan_statisticsCalcualtedCorrectly(
        self,
        portfolio_with_change_data,
    ):
        calculate_today_portfolio_statistics_task.run(portfolio_with_change_data.id)
        statistics = PortfolioStatistics.objects.first()
        assert statistics.total_nav == 100 * 1000
        assert statistics.aum == 1000 * 100
        assert statistics.units == 1000

    @pytest.mark.django_db()
    def test_portfolioWithSecurities_portfolioStatisticsTaskRanTwice_statisticsUpdatedCorrectly(
        self,
        portfolio_with_change_data,
        dummy_action,
        securities,
    ):
        calculate_today_portfolio_statistics_task.run(portfolio_with_change_data.id)
        statistics = PortfolioStatistics.objects.first()
        assert statistics.total_nav == 100 * 1000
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

        calculate_today_portfolio_statistics_task.run(portfolio_with_change_data.id)
        statistics = PortfolioStatistics.objects.first()
        assert statistics.total_nav == 150 * 1000
        assert statistics.aum == 1000 * 150
        assert statistics.units == 1000

    @pytest.mark.django_db()
    @mock.patch(
        'portfolios.tasks.portfolio_statistics.calculate_today_portfolio_statistics_task.delay'
    )
    def test_portfoliosExists_updateAllPortfoliosTaskRun_allPortfolioTasksRun(
        self, mocked_task, portfolios
    ):
        update_all_portfolio_statistics.run()
        mocked_task.assert_has_calls(
            [mock.call(portfolio.id) for portfolio in portfolios], any_order=True
        )

    @pytest.mark.django_db()
    def test_portfolioWithSecurities_portfolioStatisticsTaskForADateRan_statisticsCalcualtedCorrectly(
        self, portfolio_with_change_data
    ):
        date_str = datetime.datetime(2023, 10, 10).strftime(settings.DATE_STR_FORMAT)
        calculate_portfolio_statistics_task_for_a_date.run(
            portfolio_with_change_data.id, date_str
        )
        statistics = PortfolioStatistics.objects.get(
            portfolio=portfolio_with_change_data, date=date_str
        )
        assert statistics.total_nav == 100 * 1000
        assert statistics.aum == 1000 * 100
        assert statistics.units == 1000
