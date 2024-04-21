import datetime
from unittest import mock

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


@pytest.fixture()
def actions_for_performance(securities, single_portfolio):
    SecurityDeposit.objects.create_manual(
        portfolio=single_portfolio,
        deposit_volume=2000,
        deposit_price=2000,
        total_paid_amount=2000 * 2000,
        issuance_nav_per_unit=100,
        security=securities[0],
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    CapitalRaise.objects.create_manual(
        security=securities[0],
        portfolio=single_portfolio,
        owned_share_count_before_raise=2000,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=timezone.now() - timezone.timedelta(days=2),
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=900,
        total_value=2000 * 900,
        security=securities[0],
        datetime=timezone.now() - timezone.timedelta(days=1),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[0],
        datetime=timezone.now(),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[1],
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    CapitalRaise.objects.create_manual(
        security=securities[1],
        portfolio=single_portfolio,
        owned_share_count_before_raise=2000,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=timezone.now() - timezone.timedelta(days=2),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[2],
        datetime=timezone.now() - timezone.timedelta(days=3),
    )


@pytest.fixture
def net_zero_security_actions(single_portfolio, determined_security):
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=determined_security,
        datetime=timezone.now() - timezone.timedelta(days=3),
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=determined_security,
        datetime=timezone.now() - timezone.timedelta(days=2),
    )


class TestSecurityPerformanceAPI:
    @mock.patch(
        'securities.price.get_price_of_security_for_a_date', new=lambda x, y: 2000
    )
    @mock.patch(
        'securities.price.get_yesterday_price_of_a_security',
    )
    @pytest.mark.django_db()
    def test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_listPortfolioPerformance_allOK(
        self,
        yesterday_price,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
    ):
        yesterday_price.return_value = 1999
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date', new=lambda x, y: 2000
    )
    @mock.patch(
        'securities.price.get_yesterday_price_of_a_security',
    )
    @pytest.mark.django_db()
    def test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_RetrievePortfolioPerformance_allOK(
        self,
        yesterday_price,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        securities,
    ):
        yesterday_price.return_value = 1999
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'security__enigma_id': securities[0].enigma_id,
                },
            )
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date', new=lambda x, y: 2000
    )
    @mock.patch(
        'securities.price.get_yesterday_price_of_a_security',
    )
    @pytest.mark.django_db()
    def test_portfolioNetZeroSecurityAggregationExists_listPortfolioPerformance_noErrorHappens(
        self,
        yesterday_price,
        net_zero_security_actions,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
    ):
        yesterday_price.return_value = 1999
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date', new=lambda x, y: 2000
    )
    @mock.patch(
        'securities.price.get_yesterday_price_of_a_security',
    )
    @pytest.mark.django_db()
    def test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_listPortfolioPerformanceWithDate_allOK(
        self,
        yesterday_price,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        securities,
    ):
        yesterday_price.return_value = 1999
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=5),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
            + f'?target_date={(timezone.now() - timezone.timedelta(days=5)).date()}'
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date', new=lambda x, y: 2000
    )
    @mock.patch(
        'securities.price.get_yesterday_price_of_a_security',
    )
    @pytest.mark.django_db()
    def test_portfolioWithBuySaleCapitalRaiseActionsOfMultipleSecurities_getPortfolioPerformanceWithDate_allOK(
        self,
        yesterday_price,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        securities,
    ):
        yesterday_price.return_value = 1999
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=timezone.now() - timezone.timedelta(days=5),
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'security__enigma_id': securities[0].enigma_id,
                },
            )
            + f'?target_date={(timezone.now() - timezone.timedelta(days=5)).date()}'
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date',
        new=lambda x, y: 1000 * y.day,
    )
    @mock.patch('securities.price.get_yesterday_price_of_a_security')
    @pytest.mark.django_db()
    def test_portfolioWithMultipleActionsOnMultipleSecurities_getPortfolioPerformanceByDate_correctClosePricedReturned(
        self,
        yesterday_price,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        securities,
    ):
        yesterday_price.return_value = 1999
        target_datetime = datetime.datetime(2024, 1, 1, 12, 0, 0) - timezone.timedelta(
            days=5
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=target_datetime,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'security__enigma_id': securities[0].enigma_id,
                },
            )
            + f'?target_date={target_datetime.date()}'
        )

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @mock.patch(
        'securities.price.get_price_of_security_for_a_date',
        new=lambda x, y: 1000 * y.day,
    )
    @mock.patch(
        'securities.price.get_yesterday_price_of_a_security',
    )
    @pytest.mark.django_db()
    def test_portfolioWithMultipleActionsOnMultipleSecurities_listPortfolioPerformanceByDate_correctClosePricedReturned(
        self,
        yesterday_price,
        actions_for_performance,
        api_client_with_auth_header,
        snapshot,
        single_portfolio,
        securities,
    ):
        yesterday_price.return_value = 1999
        target_datetime = datetime.datetime(2024, 1, 1, 12, 0, 0) - timezone.timedelta(
            days=5
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=2000,
            deposit_price=2000,
            total_paid_amount=2000 * 2000,
            issuance_nav_per_unit=100,
            security=securities[0],
            datetime=target_datetime,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
            + f'?target_date={target_datetime.date()}'
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
