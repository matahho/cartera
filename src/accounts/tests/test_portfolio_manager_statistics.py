import datetime
from unittest import mock

import pytest
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.sales.models import Sale
from balance.models import BalanceChange
from securities.models import SecurityChange


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


class TestPortfolioManagerStatisticsAPI:
    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_portfolioManagerWithMultiplePortfolioExists_portfolioManagerStatisticsAPICalled_correctResponseReturned(
        self,
        industry_one_security,
        industry_two_security,
        portfolios,
        api_client_with_auth_header,
        dummy_action,
        snapshot,
        industries,
    ):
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

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_portfolioManagerWithZeroShareCountOfASecurityExists_statisticsAPICalled_listOfStatisticsReturned(
        self, snapshot, portfolios, api_client_with_auth_header, determined_security
    ):
        Buy.objects.create_manual(
            portfolio=portfolios[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 10, 13, 00, 00),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[0],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )
        Buy.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 10, 13, 00, 00),
        )
        Sale.objects.create_manual(
            portfolio=portfolios[1],
            inoperative_price=100,
            volume=100,
            total_value=100 * 100,
            security=determined_security,
            datetime=datetime.datetime(2022, 12, 11, 13, 00, 00),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:investment-statistics',
            )
        )

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_portfolioManagerExists_portfolioManagerStatisticsAPICalledWithTargetDate_correctResponseReturned(
        self,
        industry_one_security,
        industry_two_security,
        portfolios,
        api_client_with_auth_header,
        dummy_action,
        snapshot,
        industries,
    ):
        SecurityChange.objects.create(
            security=industry_one_security,
            volume_change=1000,
            portfolio=portfolios[0],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=industry_one_security,
            volume_change=-1000,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=industry_two_security,
            volume_change=700,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
            action=dummy_action,
        )
        SecurityChange.objects.create(
            security=industry_two_security,
            volume_change=500,
            portfolio=portfolios[2],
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
            + '?target_date=2023-01-01'
        )
        snapshot.assert_match(response.json())

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_portfolioManagerWithOptionAndStockExists_statisticsAPICalled_commissionAppliedOnlyOnStocksNotDerivatives(
        self,
        portfolios,
        call_security_1100,
        determined_security,
        api_client_with_auth_header,
        snapshot,
        industries,
    ):
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=1_000,
            volume=1000,
            total_value=100 * 1_000,
        )
        Buy.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1_000,
            portfolio=portfolios[1],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=portfolios[2],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=1_000,
            volume=3000,
            total_value=300 * 1_000,
        )
        Buy.objects.create_manual(
            security=call_security_1100,
            volume=400,
            inoperative_price=1000,
            total_value=400 * 1000,
            portfolio=portfolios[2],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:investment-statistics',
            )
        )
        assert (
            response.json()['value_of_securities_minus_commission']
            == 1_000_000 - 400_000 * 0.0088
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        lambda self, x, y: 100,
    )
    def test_portfolioManagerWithPrefrenseces_statisticsAPICalled_commissionAppliedOnlyOnStocksNotDerivatives(
        self,
        portfolios_with_preferences,
        call_security_1100,
        determined_security,
        api_client_with_auth_header,
        snapshot,
        industries,
    ):
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=portfolios_with_preferences[1],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=1_000,
            volume=1000,
            total_value=100 * 1_000,
        )
        Buy.objects.create_manual(
            security=call_security_1100,
            volume=200,
            inoperative_price=1000,
            total_value=200 * 1_000,
            portfolio=portfolios_with_preferences[1],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        Buy.objects.create_manual(
            security=determined_security,
            portfolio=portfolios_with_preferences[2],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            inoperative_price=1_000,
            volume=3000,
            total_value=300 * 1_000,
        )
        Buy.objects.create_manual(
            security=call_security_1100,
            volume=400,
            inoperative_price=1000,
            total_value=400 * 1000,
            portfolio=portfolios_with_preferences[2],
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:investment-statistics',
            )
        )
        assert (
            response.json()['value_of_securities_minus_commission']
            == 1_000_000 - 400_000 * 0.0088
        )  # Sale commission is 3_520
        snapshot.assert_match(response.content)
