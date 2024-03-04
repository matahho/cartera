from datetime import datetime

import pytest
from model_bakery import baker

from actions.deposits.models import Deposit
from actions.models import ActorChoice


@pytest.fixture
def deposit(single_portfolio):
    deposit = baker.prepare(
        Deposit,
        datetime=datetime.now(),
        issuance_nav_per_unit=100,
        issued_units=200,
        portfolio=single_portfolio,
        uuid='b9a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
    )
    deposit.set_actor(ActorChoice.MANUAL)
    deposit.save()
    return deposit
