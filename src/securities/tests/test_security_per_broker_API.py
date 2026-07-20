import datetime
from unittest import mock

import pytest
from django.utils import timezone
from rest_framework import status
from rest_framework.reverse import reverse

from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from actions.withdrawals.models import Withdrawal


@mock.patch('securities.price_v2.Price.get_price_of_security_for_a_date')
class TestSecuritiesPerBrokerAPI:
    @pytest.mark.django_db()
    def test_portfolioWithBrokerActions_callSecuritiesPerBrokerAPI_brokerBalancesAndSecurityVolumesReturned(
        self,
        mocked_price,
        api_client_with_auth_header,
        single_portfolio,
        brokers,
        securities,
        snapshot,
    ):
        mocked_price.return_value = 2000
        # Broker 1 Actions:
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100,
            issued_units=100,
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
        )
        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=30,
            inoperative_price=100,
            total_value=3_000,
            security=securities[0],
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 11, 0, 0)),
        )
        Sale.objects.create_manual(
            portfolio=single_portfolio,
            volume=5,
            inoperative_price=140,
            total_value=700,
            security=securities[0],
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 12, 0, 0)),
        )
        # Broker 2 Actions:
        Deposit.objects.create_manual(
            portfolio=single_portfolio,
            issuance_nav_per_unit=100000,
            issued_units=1,
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
        )

        Buy.objects.create_manual(
            portfolio=single_portfolio,
            volume=10,
            inoperative_price=100,
            total_value=1_000,
            security=securities[0],
            broker=brokers[1],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 11, 0, 0)),
        )
        Withdrawal.objects.create_manual(
            portfolio=single_portfolio,
            redemption_nav_per_unit=50,
            redeemed_units=4,
            broker=brokers[1],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 13, 0, 0)),
        )
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=7,
            deposit_price=50,
            total_paid_amount=350,
            issuance_nav_per_unit=100,
            net_cash_flow=350,
            security=securities[1],
            broker=brokers[1],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 14, 0, 0)),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:brokers-assets',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert len(response_data) == 2
        assert snapshot == response_data

    @pytest.mark.django_db()
    def test_portfolioWithoutBrokerActions_callSecuritiesPerBrokerAPI_emptyResponseReturned(
        self, mocked_price, api_client_with_auth_header, single_portfolio, snapshot
    ):

        mocked_price.return_value = 2000
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:brokers-assets',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.json() == snapshot

    @pytest.mark.django_db()
    def test_portfolioWithoutUserAccess_callSecuritiesPerBrokerAPI_forbiddenReturned(
        self, mocked_price, api_client_with_auth_header, read_access_portfolio, snapshot
    ):
        read_access_portfolio.user_accesses.update(
            has_view_access=False,
            has_edit_access=False,
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:brokers-assets',
                kwargs={'portfolio_uuid': read_access_portfolio.uuid},
            )
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert snapshot == response.json()

    @pytest.mark.django_db()
    def test_portfolioWithNonTradableSecurity_callSecuritiesPerBrokerAPI_nonTradableVolumeReturned(
        self,
        mocked_price,
        api_client_with_auth_header,
        single_portfolio,
        brokers,
        securities,
        snapshot,
    ):

        mocked_price.return_value = 2000
        SecurityDeposit.objects.create_manual(
            portfolio=single_portfolio,
            deposit_volume=20,
            deposit_price=50,
            total_paid_amount=1_000,
            issuance_nav_per_unit=100,
            net_cash_flow=1_000,
            is_tradable=False,
            security=securities[0],
            broker=brokers[0],
            datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:brokers-assets',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert len(response_data) == 1
        assert snapshot == response_data

    @pytest.mark.django_db()
    def test_brokerAssestsDontHavePrice_listAPICalled_nominalPriceConsideredForValue(
        self,
        mocked_price,
        first_broker_deposit_and_buy,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        mocked_price.return_value = None

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:brokers-assets',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )

        assert response.status_code == status.HTTP_200_OK
        response_data = response.json()
        assert len(response_data) == 1
        assert snapshot == response_data
