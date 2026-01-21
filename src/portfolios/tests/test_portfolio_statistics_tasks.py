import datetime
from unittest import mock
import pytest
from django.conf import settings
from django.utils import timezone
from django.utils.timezone import make_aware

from actions.deposits.models import Deposit
from actions.security_deposits.models import SecurityDeposit
from actions.security_withdrawals.models import SecurityWithdrawal
from actions.withdrawals.models import Withdrawal
from portfolios.models import PortfolioStatistics
from portfolios.tasks import (
    calculate_today_portfolio_statistics_task,
    update_all_portfolio_statistics,
    calculate_portfolio_statistics_task_for_a_date,
    recalculate_portfolio_statistics_from_a_date,
)
from portfolios.tasks.populate_average_capital import populate_average_capital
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

    @pytest.mark.django_db()
    @mock.patch('portfolios.tasks.portfolio_statistics.timezone.now')
    def test_portfolioWithMultipleCashFlowActionsExists_statisticsCalculated_averageCapitalCalculatedCorrectly(
        self, mocked_timezone, single_portfolio, snapshot, securities
    ):
        mocked_timezone.return_value = make_aware(
            datetime.datetime(2023, 1, 12, 12, 0, 0)
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=make_aware(datetime.datetime(2023, 1, 1, 11, 0, 0)),
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 1, 12, 0, 0)),
            issuance_nav_per_unit=1,
            issued_units=100_000,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            issuance_nav_per_unit=1,
            issued_units=1_000_000,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
        ),
        SecurityWithdrawal.objects.create_manual(
            portfolio=single_portfolio,
            withdrawal_volume=100,
            withdrawal_price=2000,
            redemption_nav_per_unit=100,
            security=securities[0],
            datetime=make_aware(datetime.datetime(2023, 1, 5, 11, 0, 0)),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 6, 12, 0, 0)),
            redemption_nav_per_unit=1,
            redeemed_units=500_000,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a5bf2db',
        ),
        recalculate_portfolio_statistics_from_a_date(
            single_portfolio.id,
            datetime.datetime.strftime(
                datetime.date(2023, 1, 1), settings.DATE_STR_FORMAT
            ),
        )
        stats = PortfolioStatistics.objects.filter(portfolio=single_portfolio).order_by(
            'date'
        )
        average_capital_map = {item.date: item.average_capital for item in stats}
        snapshot.assert_match(average_capital_map)

    @pytest.mark.django_db()
    @mock.patch('portfolios.tasks.portfolio_statistics.timezone.now')
    def test_temp_populateAverageCapital(
        self, mocked_timezone, single_portfolio, snapshot
    ):
        mocked_timezone.return_value = make_aware(
            datetime.datetime(2023, 1, 12, 12, 0, 0)
        )
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 1, 12, 0, 0)),
            issuance_nav_per_unit=1,
            issued_units=100_000,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a9bf3db',
        ),
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 2, 12, 0, 0)),
            issuance_nav_per_unit=1,
            issued_units=1_000_000,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a9bf2db',
        ),
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            datetime=make_aware(datetime.datetime(2023, 1, 6, 12, 0, 0)),
            redemption_nav_per_unit=1,
            redeemed_units=500_000,
            uuid='892dccda-12a5-4e8e-8b16-a3d64a5bf2db',
        ),
        recalculate_portfolio_statistics_from_a_date(
            single_portfolio.id,
            datetime.datetime.strftime(
                datetime.date(2023, 1, 1), settings.DATE_STR_FORMAT
            ),
        )
        stats = PortfolioStatistics.objects.filter(portfolio=single_portfolio).order_by(
            'date'
        )
        stats.update(average_capital=None)
        populate_average_capital(single_portfolio)
        average_capital_map = {item.date: item.average_capital for item in stats}
        snapshot.assert_match(average_capital_map)
