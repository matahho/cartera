import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.checkouts.models import CheckoutAndDeposit


class TestCheckoutAndDepositDeleteAPI:
    @pytest.mark.django_db()
    def test_checkoutAndDepositExists_deleteAPICalled_checkoutAndDepositDeleted(
        self, single_portfolio, api_client_with_auth_header, checkout_and_deposit
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:checkouts:checkout-and-deposits-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': checkout_and_deposit.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CheckoutAndDeposit.objects.all().exists()

    @pytest.mark.django_db()
    def test_checkoutAndDepositExists_updateAPICalled_checkoutUpdatedCorrectly(
        self,
        single_portfolio,
        api_client_with_auth_header,
        checkout_and_deposit,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:checkouts:checkout-and-deposits-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': checkout_and_deposit.uuid,
                },
            ),
            data={'datetime': datetime.datetime(2023, 10, 12, 12, 10, 12)},
        )
        assert response.status_code == status.HTTP_200_OK
        obj = CheckoutAndDeposit.objects.first()
        obj.datetime = datetime.datetime(2023, 10, 12, 12, 10, 12)
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_checkedoutReceivableExists_updateDPSDatetime_checkoutAndDepositDeleted(
        self, receivable, checkout_and_deposit, api_client_with_auth_header
    ):
        assert CheckoutAndDeposit.objects.count() == 1
        dismissal = receivable.causal_action
        api_client_with_auth_header.patch(
            reverse(
                'portfolios:stock-right-dismissals:stock-right-dismissals-detail',
                kwargs={
                    'portfolio_uuid': receivable.portfolio.uuid,
                    'uuid': dismissal.uuid,
                },
            ),
            data={'datetime': datetime.datetime(2023, 10, 12, 12, 10, 12)},
        )

        assert CheckoutAndDeposit.objects.count() == 0
