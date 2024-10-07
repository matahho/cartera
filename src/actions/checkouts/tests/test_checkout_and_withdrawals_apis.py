import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.checkouts.models import CheckoutAndWithdrawal
from receivables.models import Receivable


class TestCheckoutAndWithdrawalsAPI:
    @pytest.mark.django_db()
    def test_checkoutAndWithdrawalExists_deleteAPICalled_checkoutAndWithdrawalDeleted(
        self, single_portfolio, api_client_with_auth_header, checkout_and_withdraw
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:checkouts:checkout-and-withdrawals-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': checkout_and_withdraw.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CheckoutAndWithdrawal.objects.all().exists()

    @pytest.mark.django_db()
    def test_checkoutAndWithdrawalExists_updateAPICalled_checkoutAndWithdrawalUpdated(
        self,
        single_portfolio,
        api_client_with_auth_header,
        checkout_and_withdraw,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:checkouts:checkout-and-withdrawals-detail',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': checkout_and_withdraw.uuid,
                },
            ),
            data={
                'redemption_nav_per_unit': 3_000,
                'datetime': datetime.datetime(2023, 10, 12, 12, 10, 12),
            },
        )
        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)
        checkout = CheckoutAndWithdrawal.objects.first()
        assert checkout.redemption_nav_per_unit == 3_000
        assert checkout.datetime == datetime.datetime(
            2023, 10, 12, 12, 10, 12, tzinfo=datetime.timezone.utc
        )

    @pytest.mark.django_db()
    def test_checkedoutReceivableExists_updateDPSDatetime_checkoutAndWithdrawDeleted(
        self, receivable, checkout_and_withdraw, api_client_with_auth_header
    ):
        assert CheckoutAndWithdrawal.objects.count() == 1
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

        assert CheckoutAndWithdrawal.objects.count() == 0

    @pytest.mark.django_db()
    def test_checkedoutReceivableExists_updateDismissalDatetime_checkoutAndWithdrawDeleted(
        self, stock_right_dismissal, api_client_with_auth_header
    ):
        assert Receivable.objects.count() == 1
        rec = Receivable.objects.first()
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=stock_right_dismissal.portfolio,
            receivable=rec,
            redemption_nav_per_unit=1000,
            datetime=datetime.datetime(2023, 10, 12, 12, 10, 12),
            uuid='28628d0d-55e4-4bbc-a156-e93b77a1dc6c',
        )

        assert CheckoutAndWithdrawal.objects.count() == 1

        api_client_with_auth_header.patch(
            reverse(
                'portfolios:stock-right-dismissals:stock-right-dismissals-detail',
                kwargs={
                    'portfolio_uuid': rec.portfolio.uuid,
                    'uuid': stock_right_dismissal.uuid,
                },
            ),
            data={'datetime': datetime.datetime(2019, 10, 12, 12, 10, 12)},
        )

        assert CheckoutAndWithdrawal.objects.count() == 0
