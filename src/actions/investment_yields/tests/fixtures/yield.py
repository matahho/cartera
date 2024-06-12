from datetime import datetime
import pytest
from model_bakery import baker
from actions.investment_yields.models import InvestmentYield
from actions.models import ActorChoice


@pytest.fixture
def investment_yield(single_portfolio, determined_security):
    investment_yield = baker.prepare(
        InvestmentYield,
        datetime=datetime.now(),
        total_value=2_000_000,
        security=determined_security,
        portfolio=single_portfolio,
        uuid='1f23ccde-489f-4f6c-be9d-471dd42862c5',
    )
    investment_yield.set_actor(ActorChoice.MANUAL)
    investment_yield.save()
    return investment_yield
