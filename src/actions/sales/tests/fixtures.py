from datetime import datetime

import pytest
from model_bakery import baker

from actions.models import ActorChoice
from actions.sales.models import Sale


@pytest.fixture
def sale(single_portfolio, determined_security):
    sale = baker.prepare(
        Sale,
        datetime=datetime.now(),
        volume=100,
        inoperative_price=200,
        total_value=200 * 100,
        security=determined_security,
        portfolio=single_portfolio,
        uuid='29a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
    )
    sale.set_actor(ActorChoice.MANUAL)
    sale.save()
    return sale
