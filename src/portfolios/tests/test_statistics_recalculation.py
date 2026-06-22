import datetime
from unittest import mock

import pytest

from actions.models import BaseAction
from core.redis import redis_db
from portfolios import statistics_management
from portfolios.models import PortfolioStatistics
from portfolios.tasks import (
    recalculate_all_portfolios_statistics,
    recalculate_portfolio_statistics,
)
from portfolios.statistics_management import get_and_flush_portfolio_recalculation_dates


class TestStatisticsRecalculation:
    def setup_method(self, method):
        redis_db.flushall()

    @pytest.mark.django_db()
    def test_portfolioExists_actionCreated_recalculationDateAddedToCache(
        self, single_portfolio, dummy_action
    ):
        dates = statistics_management.get_and_flush_portfolio_recalculation_dates(
            single_portfolio.uuid
        )
        assert len(dates) == 1
        assert dates[0] == datetime.date(2023, 1, 1)

    @pytest.mark.django_db()
    @mock.patch('portfolios.tasks.portfolio_statistics.timezone.now')
    def test_recalculationDateExists_portfolioRecalculationTaskRun_statisticsCalculatedCorrectly(
        self,
        mocked_timezone,
        single_portfolio,
        dummy_action,
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 5, 12, 0, 0)
        assert PortfolioStatistics.objects.count() == 0
        recalculate_all_portfolios_statistics.run()
        assert PortfolioStatistics.objects.count() == 5

    @pytest.mark.django_db()
    @mock.patch('accounts.tasks.portfolio_manager_statistics.timezone.now')
    def test_recalculationDateExists_recalculationTaskRun_datesClearedAfterWard(
        self,
        mocked_timezone,
        single_portfolio,
        dummy_action,
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 5, 12, 0, 0)
        dates = statistics_management.get_and_flush_portfolio_recalculation_dates(
            single_portfolio.uuid
        )
        assert len(dates) == 1
        recalculate_all_portfolios_statistics.run()
        dates = statistics_management.get_and_flush_portfolio_recalculation_dates(
            single_portfolio.uuid
        )
        assert len(dates) == 0

    @pytest.mark.django_db()
    def test_portfolioWithActionExist_deleteTheAction_recalculateStatisticsSinceTheDeletedActionDate(
        self, dummy_action
    ):
        portfolio = dummy_action.portfolio
        action_date = dummy_action.datetime.date()

        get_and_flush_portfolio_recalculation_dates(portfolio.uuid)
        assert len(get_and_flush_portfolio_recalculation_dates(portfolio.uuid)) == 0

        dummy_action.delete()
        recalculation_dates = get_and_flush_portfolio_recalculation_dates(
            portfolio.uuid
        )
        assert len(recalculation_dates) == 1
        assert min(recalculation_dates) == action_date

    @pytest.mark.django_db()
    @mock.patch('portfolios.tasks.portfolio_statistics.timezone.now')
    def test_portfolioWithOldStatisticsAndSomeAction_recalculatePortfolioStatistics_statisticsBeforeFirstActionDeleted(
        self, mocked_timezone, portfolio_with_a_lot_of_statistics_data, all_actions
    ):
        mocked_timezone.return_value = datetime.datetime(2023, 1, 5, 12, 0, 0)

        first_action = BaseAction.objects.all().first()
        assert (
            PortfolioStatistics.objects.filter(
                date__lt=first_action.datetime.date()
            ).count()
            != 0
        )
        recalculate_all_portfolios_statistics.run()
        assert (
            PortfolioStatistics.objects.filter(
                date__lt=first_action.datetime.date()
            ).count()
            == 0
        )

    @pytest.mark.django_db()
    def test_portfolioExists_recalculatePortfolioStatisticsButRecalculationDatesIsEmpty_noCalculationOccur(
        self, single_portfolio
    ):
        assert PortfolioStatistics.objects.count() == 0
        get_and_flush_portfolio_recalculation_dates(single_portfolio.uuid)
        recalculate_portfolio_statistics.run(single_portfolio.id)
        assert PortfolioStatistics.objects.count() == 0

    @pytest.mark.django_db()
    def test_portfolioWithSomeActionsExists_deleteGetCalledOnAqueryset_dateAddedToRecalculationStatistics(
        self,
        all_actions,
        single_portfolio,
    ):
        get_and_flush_portfolio_recalculation_dates(single_portfolio.uuid)
        BaseAction.objects.all().delete()
        assert (
            len(get_and_flush_portfolio_recalculation_dates(single_portfolio.uuid)) > 0
        )

    @pytest.mark.django_db()
    def test_portfolioExistsWithOnlyOneAction_deleteTheAction_CalculationOccurCorrectly(
        self, single_portfolio, dummy_action
    ):
        get_and_flush_portfolio_recalculation_dates(single_portfolio.uuid)
        dummy_action.delete()
        recalculate_portfolio_statistics.run(single_portfolio.id)
        assert PortfolioStatistics.objects.count() == 0
