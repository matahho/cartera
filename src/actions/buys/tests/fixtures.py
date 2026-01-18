from datetime import datetime

import pytest
from model_bakery import baker

from actions.buys.models import Buy
from actions.models import ActorChoice


@pytest.fixture
def buy(single_portfolio, determined_security):
    buy = baker.prepare(
        Buy,
        datetime=datetime.now(),
        volume=100,
        inoperative_price=200,
        total_value=200 * 100,
        security=determined_security,
        portfolio=single_portfolio,
        uuid='19a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
    )
    buy.set_actor(ActorChoice.MANUAL)
    buy.save()
    return buy


@pytest.fixture
def fixed_datetime_buy(single_portfolio, determined_security):
    import pytz

    buy = baker.prepare(
        Buy,
        datetime=datetime(2026, 1, 1, 12, 0, 0, tzinfo=pytz.utc),
        volume=100,
        inoperative_price=900,
        total_value=900 * 100,
        security=determined_security,
        portfolio=single_portfolio,
        uuid='19a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
    )
    buy.set_actor(ActorChoice.MANUAL)
    buy.save()
    return buy
