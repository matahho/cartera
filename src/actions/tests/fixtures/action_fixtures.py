import datetime

import pytest
from model_bakery import baker

from actions.deposits.models import Deposit


@pytest.fixture()
def dummy_action(single_portfolio):
    return baker.make(
        Deposit,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        issuance_nav_per_unit=0,
        issued_units=0,
        portfolio=single_portfolio,
    )
