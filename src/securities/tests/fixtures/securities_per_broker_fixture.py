import datetime

import pytest
from django.utils import timezone

from actions.buys.models import Buy
from actions.deposits.models import Deposit


@pytest.fixture
def first_broker_deposit_and_buy(determined_security, brokers, single_portfolio):
    _deposit = Deposit.objects.create_manual(
        portfolio=single_portfolio,
        issuance_nav_per_unit=1000,
        issued_units=1000,
        broker=brokers[0],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
    )
    _buy = Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=3000,
        inoperative_price=100,
        total_value=300_000,
        security=determined_security,
        broker=brokers[0],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 2, 11, 0, 0)),
    )
    return [_deposit, _buy]


@pytest.fixture
def second_broker_deposit_and_buy(determined_security, brokers, single_portfolio):
    _deposit = Deposit.objects.create_manual(
        portfolio=single_portfolio,
        issuance_nav_per_unit=1000,
        issued_units=1000,
        broker=brokers[1],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 3, 10, 0, 0)),
    )
    _buy = Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=500,
        inoperative_price=1000,
        total_value=500_000,
        security=determined_security,
        broker=brokers[1],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 4, 11, 0, 0)),
    )
    return [_deposit, _buy]


@pytest.fixture
def buy_put_option(put_security_900, brokers, single_portfolio):
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=30,
        inoperative_price=10,
        total_value=300,
        security=put_security_900,
        broker=brokers[0],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=10,
        inoperative_price=12,
        total_value=120,
        security=put_security_900,
        broker=brokers[1],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 11, 0, 0)),
    )


@pytest.fixture
def buy_call_option(call_security_1100, brokers, single_portfolio):
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=30,
        inoperative_price=10,
        total_value=300,
        security=call_security_1100,
        broker=brokers[0],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 10, 0, 0)),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=10,
        inoperative_price=12,
        total_value=120,
        security=call_security_1100,
        broker=brokers[1],
        datetime=timezone.make_aware(datetime.datetime(2026, 1, 1, 11, 0, 0)),
    )
