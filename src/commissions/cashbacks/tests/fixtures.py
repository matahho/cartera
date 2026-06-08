import datetime

import pytest

from commissions.cashbacks.models import Cashback
from commissions.cashbacks.repository import CashbackRepository


@pytest.fixture(autouse=True)
def clear_cashback_repo():
    CashbackRepository._instances = {}


@pytest.fixture
def cashback(single_portfolio, broker):
    return Cashback.objects.create(
        uuid='a168b2e3-dd0a-4e7f-aec5-48292fd83c76',
        portfolio=single_portfolio,
        start_date=datetime.date(2026, 1, 1),
        end_date=datetime.date(2027, 1, 1),
        cashback_rate='0.40000',
        broker=broker,
    )
