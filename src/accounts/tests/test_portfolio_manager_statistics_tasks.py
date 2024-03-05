from unittest import mock

import pytest
from model_bakery import baker

from accounts.models import User, PortfolioManagerStatistics
from accounts.tasks import (
    update_all_portfolio_managers_statistics,
    calculate_today_portfolio_manager_statistics,
)


class TestPortfolioManagerStatisticsTasks:
    @mock.patch(
        'accounts.tasks.portfolio_manager_statistics.calculate_today_portfolio_manager_statistics.delay'
    )
    @pytest.mark.django_db()
    def test_multiplePortfolioManagerExist_calculateAllPortfolioManagersStatisticsTaskRan_statisticsCalculatedCorrectly(
        self, mocked_task, user, dummy_action
    ):
        baker.make('accounts.User')
        portfolio_managers = User.objects.all()
        update_all_portfolio_managers_statistics.run()
        mocked_task.assert_has_calls(
            [mock.call(manager.enigma_id) for manager in portfolio_managers],
            any_order=True,
        )

    @pytest.mark.django_db()
    def test_portfolioManagerExists_calculatePortfolioManagerStatisticsTaskRan_statisticsCalculatedCorrectly(
        self, user, dummy_action
    ):
        calculate_today_portfolio_manager_statistics.run(user.enigma_id)
        assert PortfolioManagerStatistics.objects.count() == 1

    @pytest.mark.django_db()
    def test_portfolioManagerWithNoActionExists_calculateTaskRun_noErrorOccured(
        self, user
    ):
        calculate_today_portfolio_manager_statistics(user.enigma_id)
