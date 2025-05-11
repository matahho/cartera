import datetime
import zoneinfo
from unittest import mock

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


@pytest.fixture()
def actions_for_option_performance(
    put_security_900, call_security_1100, single_portfolio
):
    SecurityDeposit.objects.create_manual(
        portfolio=single_portfolio,
        deposit_volume=2000,
        deposit_price=2000,
        total_paid_amount=2000 * 2000,
        issuance_nav_per_unit=100,
        security=put_security_900,
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=900,
        total_value=2000 * 900,
        security=call_security_1100,
        datetime=timezone.now() - timezone.timedelta(days=1),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=put_security_900,
        datetime=timezone.now(),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=call_security_1100,
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=call_security_1100,
        datetime=timezone.now() - timezone.timedelta(days=3),
    )


@pytest.fixture
def net_zero_security_actions(single_portfolio, call_security_1100):
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=call_security_1100,
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=call_security_1100,
        datetime=timezone.now() - timezone.timedelta(days=2),
    )


class TestOptionPerformanceAPI:
    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, enigma_id, y: int(enigma_id) * 20,
    )
    @pytest.mark.django_db()
    def test_portfolioOwningMultipleOptions_optionListAPICalled_allOK(
        self,
        actions_for_option_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )

        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 2000,
    )
    @pytest.mark.django_db()
    def test_portfolioNetZeroOptionExists_listPortfolioPerformance_emptyResponseReturned(
        self,
        net_zero_security_actions,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 2000,
    )
    @pytest.mark.django_db()
    def test_portfolioWithMultipleOptionsExists_listPortfolioPerformanceWithDate_allOK(
        self,
        actions_for_option_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        call_security_1100,
    ):
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=call_security_1100,
            datetime=timezone.now() - timezone.timedelta(days=5),
        )
        target_date = (
            (timezone.now() - timezone.timedelta(days=5))
            .astimezone(tz=zoneinfo.ZoneInfo('Asia/Tehran'))
            .date()
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
            + f'?target_date={target_date}'
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price_v2.Price.get_price_of_security_for_a_date',
        new=lambda self, x, y: 1000 * y.day,
    )
    @pytest.mark.django_db()
    def test_portfolioWithMultipleActionsOnMultipleSecurities_getPortfolioPerformanceByDate_correctClosePricedReturned(
        self,
        actions_for_option_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        call_security_1100,
    ):
        target_datetime = datetime.datetime(2024, 1, 1, 12, 0, 0) - timezone.timedelta(
            days=5
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=call_security_1100,
            datetime=target_datetime,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
            + f'?target_date={target_datetime.date()}'
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
