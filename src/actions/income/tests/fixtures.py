from datetime import datetime

import pytest
from actions.income.models import Income


@pytest.fixture
def income(single_portfolio):
    return Income.objects.create_manual(
        portfolio=single_portfolio,
        amount=1_000_000,
        portfolio_manager_description='Random Income Description',
        datetime=datetime(2020, 1, 1, 12, 50, 0),
        uuid='9661d694-9197-4377-ae0e-8d025e9a2e47',
    )
