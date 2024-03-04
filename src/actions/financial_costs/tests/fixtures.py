from datetime import datetime

import pytest
from model_bakery import baker

from actions.financial_costs.models import FinancialCost
from actions.models import ActorChoice


@pytest.fixture
def financial_cost(single_portfolio):
    f_cost = baker.prepare(
        FinancialCost,
        datetime=datetime.now(),
        amount=4000,
        portfolio=single_portfolio,
        uuid='8f8520ed-5346-45e0-a56b-81563ced31ab',
    )
    f_cost.set_actor(ActorChoice.MANUAL)
    f_cost.save()
    return f_cost
