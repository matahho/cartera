import datetime

import pytest

from actions.cost_amendments.models import CostAmendment


@pytest.fixture
def cost_amendment(single_portfolio, determined_security):
    return CostAmendment.objects.create_manual(
        datetime=datetime.datetime(2025, 2, 14, 11, 0, 0),
        security=determined_security,
        portfolio=single_portfolio,
        change_amount=1000,
        uuid='e5711841-d888-4d01-9b6d-e9d420ebe01e',
    )
