from datetime import datetime

import pytest
from model_bakery import baker

from actions.financial_costs.models import FinancialCost


@pytest.fixture
def financial_cost(single_portfolio):
    return baker.make(
        FinancialCost,
        datetime=datetime.now(),
        amount=4000,
        portfolio=single_portfolio,
        uuid='8f8520ed-5346-45e0-a56b-81563ced31ab',
    )
