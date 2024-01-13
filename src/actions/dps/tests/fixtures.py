import datetime

import pytest

from actions.dps.models import DPS


@pytest.fixture
def dps(single_portfolio, determined_security):
    return DPS.objects.create(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        dividend_per_share=2000,
        share_count=100,
        security=determined_security,
    )
