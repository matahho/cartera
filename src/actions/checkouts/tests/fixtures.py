import datetime

import pytest

from actions.checkouts.models import CheckoutAndDeposit, CheckoutAndWithdrawal
from actions.deposits.models import Deposit


@pytest.fixture
def checkout_and_deposit(single_portfolio, determined_security):
    target_date = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc)
    Deposit.objects.create_manual(
        portfolio=single_portfolio,
        issuance_nav_per_unit=1000,
        issued_units=2,
        datetime=target_date - datetime.timedelta(days=1),
    )
    return CheckoutAndDeposit.objects.create_manual(
        portfolio=single_portfolio,
        amount=1000,
        security=determined_security,
        datetime=target_date,
        uuid='39b903ec-0ec0-4d29-bad4-07c63edff391',
    )


@pytest.fixture
def checkout_and_withdraw(single_portfolio, determined_security):
    target_date = datetime.datetime(2023, 1, 1, 12, 0, 0, tzinfo=datetime.timezone.utc)
    Deposit.objects.create_manual(
        portfolio=single_portfolio,
        issuance_nav_per_unit=1000,
        issued_units=2,
        datetime=target_date - datetime.timedelta(days=1),
    )
    return CheckoutAndWithdrawal.objects.create_manual(
        portfolio=single_portfolio,
        amount=1000,
        redemption_nav_per_unit=1000,
        security=determined_security,
        datetime=target_date,
        uuid='28628d0d-55e4-4bbc-a156-e93b77a1dc6c',
    )
