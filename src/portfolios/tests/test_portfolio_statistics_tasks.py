import datetime
from unittest import mock
import pytest
from django.conf import settings
from django.utils import timezone
from portfolios.models import PortfolioStatistics
from portfolios.tasks import (
    calculate_today_portfolio_statistics_task,
    update_all_portfolio_statistics,
    calculate_portfolio_statistics_task_for_a_date,
    recalculate_portfolio_statistics_from_a_date,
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

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, security, date: 100,
    )
    @pytest.mark.django_db
    def test_recalculate_portfolio_statistics_from_a_date_includes_future_data(
        self, portfolio_with_change_data, dummy_action, securities
    ):
        """
        This test reproduces the bug in `recalculate_portfolio_statistics_from_a_date`:
        The task prefetches unfiltered data and passes it directly into
        PortfolioPerformanceAnalyzer, so it mistakenly includes future SecurityChanges.

        Expected:
            - For a given day, total_nav should reflect only data up to that day.
        Bug:
            - When recalc task runs, total_nav is larger because future SecurityChange
              was included.
        """

        portfolio = portfolio_with_change_data
        target_date = datetime.date(2023, 1, 1)
        target_date_str = target_date.strftime('%Y-%m-%d')

        future_dt = timezone.make_aware(
            datetime.datetime(2023, 1, 2, 13, 0, 0), timezone.get_current_timezone()
        )
        SecurityChange.objects.create(
            portfolio=portfolio,
            action=dummy_action,
            datetime=future_dt,
            volume_change=500,
            is_tradable=True,
            security=securities[0],
        )

        calculate_portfolio_statistics_task_for_a_date.run(
            portfolio.id, target_date_str
        )
        correct_stats = PortfolioStatistics.objects.get(
            portfolio=portfolio, date=target_date
        )
        expected_total_nav = 100 * 1000

        assert correct_stats.total_nav == expected_total_nav

        recalculate_portfolio_statistics_from_a_date.run(portfolio.id, target_date_str)
        buggy_stats = PortfolioStatistics.objects.get(
            portfolio=portfolio, date=target_date
        )

        assert buggy_stats.total_nav == correct_stats.total_nav
