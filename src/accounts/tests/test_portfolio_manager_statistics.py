import datetime
from unittest import mock

import pytest
from rest_framework.reverse import reverse

from balance.models import BalanceChange
from portfolios.models import PortfolioStatistics
from securities.models import SecurityChange


class TestPortfolioManagerStatisticsAPI:
    @mock.patch('securities.price.fetch_security_price_from_core')
    @pytest.mark.django_db()
    def test_portfolioManagerWithMultiplePortfolioExists_portfolioManagerStatisticsAPICalled_correctResponseReturned(
        self,
        mocked_price_api,
        industry_one_security,
        industry_two_security,
        portfolios,
        api_client_with_auth_header,
        dummy_action,
        snapshot,
    ):
        mocked_price_api.return_value = {'close_price': 100}
        SecurityChange.objects.create(
            security=industry_one_security,
            volume_change=1000,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=industry_two_security,
            volume_change=1000,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=industry_one_security,
            volume_change=700,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=industry_two_security,
            volume_change=500,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        PortfolioStatistics.objects.create(
            portfolio=portfolios[0],
            date=datetime.date(2023, 1, 1),
            units=100,
            nav_per_unit=1000,
            total_nav=100 * 1000,
            aum=100_000,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[0],
            change_amount=1000,
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[0],
            change_amount=2000,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[1],
            change_amount=1000,
            datetime=datetime.datetime(2023, 1, 2, 12, 0, 0),
            action=dummy_action,
        )
        BalanceChange.objects.create(
            portfolio=portfolios[1],
            change_amount=-8000,
            datetime=datetime.datetime(2023, 1, 3, 12, 0, 0),
            action=dummy_action,
        )
        PortfolioStatistics.objects.create(
            portfolio=portfolios[0],
            date=datetime.date(2023, 1, 2),
            units=100,
            nav_per_unit=1050,
            total_nav=100 * 1050,
            aum=105_000,
        )
        PortfolioStatistics.objects.create(
            portfolio=portfolios[1],
            date=datetime.date(2023, 1, 2),
            units=100,
            nav_per_unit=1010,
            total_nav=100 * 1010,
            aum=101_000,
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:investment-statistics',
            )
        )
        snapshot.assert_match(response.content)
