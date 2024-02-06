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
