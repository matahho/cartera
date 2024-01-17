import datetime
from unittest import mock

import pytest
from rest_framework.reverse import reverse

from balance.models import BalanceChange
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

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:investment-statistics',
            )
        )
        snapshot.assert_match(response.content)
