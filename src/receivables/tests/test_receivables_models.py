import datetime

import pytest

from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal
from actions.stock_right_dismissals.models import StockRightDismissal
from receivables.models import Receivable


class TestReceivablesModel:
    @pytest.mark.django_db()
    def test_checkedoutReceivableExist_modifyCausalActionDPSDate_checkoutAndDepositActionDeleted(
        self, receivable, checkout_and_deposit
    ):
        dps = receivable.causal_action
        assert CheckoutAndDeposit.objects.count() == 1
        dps.datetime = datetime.datetime(2024, 10, 10, 10, 10, 0)
        dps.save()
        assert CheckoutAndDeposit.objects.count() == 0

    @pytest.mark.django_db()
    def test_checkedoutReceivableExist_modifyCausalActionDPSDate_checkoutAndWithdrawActionDeleted(
        self, receivable, checkout_and_withdraw
    ):
        dps = receivable.causal_action
        assert CheckoutAndWithdrawal.objects.count() == 1
        dps.datetime = datetime.datetime(2024, 10, 10, 10, 10, 0)
        dps.save()
        assert CheckoutAndWithdrawal.objects.count() == 0

    @pytest.mark.django_db()
    def test_checkedoutReceivableExist_modifyCausalActionDismissalDate_checkoutAndWithdrawActionDeleted(
        self, stock_right_dismissal
    ):
        assert Receivable.objects.count() == 1
        rec = Receivable.objects.first()
        CheckoutAndWithdrawal.objects.create_manual(
            portfolio=rec.portfolio,
            receivable=rec,
            redemption_nav_per_unit=1000,
            datetime=datetime.datetime(2024, 10, 10, 10, 10, 0),
            uuid='28628d0d-55e4-4bbc-a156-e93b77a1dc6c',
        )
        assert CheckoutAndWithdrawal.objects.count() == 1
        stock_right_dismissal.datetime = datetime.datetime(2000, 10, 10, 10, 10, 0)
        stock_right_dismissal.save()

        assert Receivable.objects.count() == 1
        assert StockRightDismissal.objects.count() == 1
        assert CheckoutAndWithdrawal.objects.count() == 0

    @pytest.mark.django_db()
    def test_checkedoutReceivableExist_modifyCausalActionDismissalDate_checkoutAndDepositActionDeleted(
        self, stock_right_dismissal
    ):
        assert Receivable.objects.count() == 1
        rec = Receivable.objects.first()
        CheckoutAndDeposit.objects.create_manual(
            portfolio=rec.portfolio,
            receivable=rec,
            datetime=datetime.datetime(2024, 10, 10, 10, 10, 0),
            uuid='28628d0d-55e4-4bbc-a156-e93b77a1dc6c',
        )

        assert CheckoutAndDeposit.objects.count() == 1
        stock_right_dismissal.datetime = datetime.datetime(2000, 10, 10, 10, 10, 0)
        stock_right_dismissal.save()

        assert Receivable.objects.count() == 1
        assert StockRightDismissal.objects.count() == 1
        assert CheckoutAndDeposit.objects.count() == 0
