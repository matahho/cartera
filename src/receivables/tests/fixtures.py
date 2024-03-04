import datetime

import pytest

from actions.dps.models import DPS
from receivables.models import Receivable, ReceivableTypeChoice


@pytest.fixture
def dummy_dps_action(single_portfolio, determined_security):
    dps = DPS.objects.create_manual(
        portfolio=single_portfolio,
        security=determined_security,
        share_count=100,
        dividend_per_share=100,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
    )
    Receivable.objects.all().delete()
    return dps


@pytest.fixture
def receivable(single_portfolio, dummy_dps_action, determined_security):
    return Receivable.objects.create(
        causal_action=dummy_dps_action,
        portfolio=single_portfolio,
        security=determined_security,
        amount=10000,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        type=ReceivableTypeChoice.dps,
        id='adffa5ec-f9a8-4684-b091-cb5d964f150c',
    )


@pytest.fixture
def receivables(single_portfolio, determined_security):
    receivables = []
    for i in range(10):
        dps = DPS.objects.create_manual(
            portfolio=single_portfolio,
            security=determined_security,
            share_count=100 + i,
            dividend_per_share=100 + i,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        )
        receivables.append(Receivable.objects.get(causal_action=dps))

    return receivables
