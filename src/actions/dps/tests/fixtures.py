import datetime

import pytest

from actions.dps.models import DPS
from securities.models import SecurityChange


@pytest.fixture
def dps(single_portfolio, determined_security, dummy_action):
    SecurityChange.objects.create(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 11, 0, 0),
        volume_change=100,
        security=determined_security,
        action=dummy_action,
    )
    return DPS.objects.create_manual(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        dividend_per_share=2000,
        security=determined_security,
        uuid='ef93070f-b1dc-4f57-9671-e415d7b1c9e2',
        share_count=100,
    )


@pytest.fixture
def dps_with_payday(single_portfolio, determined_security, dummy_action):
    SecurityChange.objects.create(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 11, 0, 0),
        volume_change=100,
        security=determined_security,
        action=dummy_action,
    )
    return DPS.objects.create_manual(
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 1, 1, 12, 0, 0),
        payday=datetime.date(2024, 1, 1),
        dividend_per_share=2000,
        security=determined_security,
        uuid='ef93070f-b1dc-4f57-9671-e415d7b1d9e2',
        share_count=100,
    )
