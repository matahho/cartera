from datetime import datetime

import pytest
from model_bakery import baker

from actions.buys.models import Buy


@pytest.fixture
def buy(single_portfolio, determined_security):
    return baker.make(
        Buy,
        datetime=datetime.now(),
        volume=100,
        inoperative_price=200,
        total_value=200 * 100,
        security=determined_security,
        portfolio=single_portfolio,
        uuid='19a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
    )
