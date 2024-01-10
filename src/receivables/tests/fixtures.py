import datetime

import pytest
from model_bakery import baker

from receivables.models import Receivable, ReceivableTypeChoice


@pytest.fixture
def receivable(single_portfolio, dummy_action, determined_security):
    return Receivable.objects.create(
        causal_action=dummy_action,
        portfolio=single_portfolio,
        security=determined_security,
        amount=10000,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        type=ReceivableTypeChoice.dps,
    )


@pytest.fixture
def receivables(single_portfolio, dummy_action, determined_security):
    return baker.make(
        Receivable,
        causal_action=dummy_action,
        portfolio=single_portfolio,
        security=determined_security,
        amount=10000,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        type=ReceivableTypeChoice.dps,
        _quantity=10,
    )
