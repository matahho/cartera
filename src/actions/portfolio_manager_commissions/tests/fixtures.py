from datetime import datetime

import pytest
from model_bakery import baker

from actions.models import ActorChoice
from actions.portfolio_manager_commissions.models import PortfolioManagerCommission


@pytest.fixture
def portfolio_manager_commission(single_portfolio):
    pm_com = baker.prepare(
        PortfolioManagerCommission,
        datetime=datetime.now(),
        amount=1000,
        portfolio=single_portfolio,
        uuid='417df166-a5c0-447a-ae81-951ed6b40dcf',
    )
    pm_com.set_actor(ActorChoice.MANUAL)
    pm_com.save()
    return pm_com
