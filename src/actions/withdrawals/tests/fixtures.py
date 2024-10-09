from datetime import datetime

import pytest
from model_bakery import baker

from actions.models import ActorChoice
from actions.withdrawals.models import Withdrawal


@pytest.fixture
def withdrawal(single_portfolio):
    withdrawal = baker.prepare(
        Withdrawal,
        datetime=datetime.now(),
        redemption_nav_per_unit=100,
        redeemed_units=200,
        portfolio=single_portfolio,
        uuid='a9a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
    )
    withdrawal.set_actor(ActorChoice.MANUAL)
    withdrawal.save()
    return withdrawal
