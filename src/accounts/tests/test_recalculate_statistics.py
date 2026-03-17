import datetime
import zoneinfo
from unittest import mock

import pytest

from accounts import statistics_management
from accounts.models import PortfolioManagerStatistics
from accounts.statistics_management import (
    get_and_flush_portfolio_manager_recalculation_dates,
)
from accounts.tasks import (
    recalculate_all_portfolio_managers_statistics,
    recalculate_portfolio_manager_statistics,
)
from actions.models import BaseAction
from core.redis import redis_db


class TestPortfolioManagerStatisticsRecalculation:
    def setup_method(self, method):
        redis_db.flushall()

    @pytest.mark.django_db()
    def test_portfolioManagerExists_actionCreated_recalculationDateAddedToCache(
        self, single_portfolio, dummy_action
    ):
        dates = (
            statistics_management.get_and_flush_portfolio_manager_recalculation_dates(
                single_portfolio.portfolio_manager.enigma_id
            )
        )
        assert len(dates) == 1
        assert dates[0] == datetime.date(2023, 1, 1)

    @pytest.mark.django_db()
    @mock.patch('accounts.tasks.portfolio_manager_statistics.timezone.now')
    def test_recalculationDateExists_recalculationTaskRun_statisticsCalculatedCorrectly(
        self, mocked_timezone, single_portfolio, dummy_action
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 5, 12, 0, 0, tzinfo=zoneinfo.ZoneInfo('UTC')
        )
        assert PortfolioManagerStatistics.objects.count() == 0
        recalculate_all_portfolio_managers_statistics.run()
        assert PortfolioManagerStatistics.objects.count() == 5

    @pytest.mark.django_db()
    @mock.patch('accounts.tasks.portfolio_manager_statistics.timezone.now')
    def test_recalculationDateExists_recalculationTaskRun_datesClearedAfterWard(
        self, mocked_timezone, single_portfolio, dummy_action
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 5, 12, 0, 0)
        dates = (
            statistics_management.get_and_flush_portfolio_manager_recalculation_dates(
                single_portfolio.portfolio_manager.enigma_id
            )
        )
        assert len(dates) == 1
        recalculate_all_portfolio_managers_statistics.run()
        dates = (
            statistics_management.get_and_flush_portfolio_manager_recalculation_dates(
                single_portfolio.portfolio_manager.enigma_id
            )
        )
        assert len(dates) == 0

    @pytest.mark.django_db()
    def test_portfolioManagerWithActionExist_deleteTheAction_recalculateStatisticsSinceTheDeletedActionDate(
        self, dummy_action
    ):
        portfolio_manager = dummy_action.portfolio.portfolio_manager
        action_date = dummy_action.datetime.date()

        get_and_flush_portfolio_manager_recalculation_dates(portfolio_manager.enigma_id)
        assert (
            len(
                get_and_flush_portfolio_manager_recalculation_dates(
                    portfolio_manager.enigma_id
                )
            )
            == 0
        )

        dummy_action.delete()
        recalculation_dates = get_and_flush_portfolio_manager_recalculation_dates(
            portfolio_manager.enigma_id
        )
        assert len(recalculation_dates) == 1
        assert min(recalculation_dates) == action_date

    @pytest.mark.django_db()
    @mock.patch('accounts.tasks.portfolio_manager_statistics.timezone.now')
    def test_portfolioManagerWithOldStatisticsAndSomeAction_recalculationTaskRun_statisticsBeforeFirstActionDeleted(
        self,
        mocked_timezone,
        portfolio_manager_with_a_lot_of_statistics_data,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 1, 5, 12, 0, 0, tzinfo=zoneinfo.ZoneInfo('UTC')
        )

        first_action = BaseAction.objects.all().first()
        assert (
            PortfolioManagerStatistics.objects.filter(
                date__lt=first_action.datetime.date()
            ).count()
            != 0
        )
        recalculate_all_portfolio_managers_statistics.run()
        assert (
            PortfolioManagerStatistics.objects.filter(
                date__lt=first_action.datetime.date()
            ).count()
            == 0
        )

    @pytest.mark.django_db()
    def test_portfolioManagerExists_recalculatePortfolioManagerStatisticButRecalculationDatesIsEmpty_noCalculationOccur(
        self, single_portfolio
    ):
        assert PortfolioManagerStatistics.objects.count() == 0
        get_and_flush_portfolio_manager_recalculation_dates(
            single_portfolio.portfolio_manager.enigma_id
        )
        recalculate_portfolio_manager_statistics.run(
            single_portfolio.portfolio_manager.enigma_id
        )
        assert PortfolioManagerStatistics.objects.count() == 0
