import datetime

import pytest

from actions.dps.models import DPS
from actions.stock_right_dismissals.models import StockRightDismissal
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
        if i % 2 == 0:
            _dps = DPS.objects.create_manual(
                portfolio=single_portfolio,
                security=determined_security,
                share_count=100 + i,
                dividend_per_share=100 + i,
                datetime=datetime.datetime(2023, 10, 10, 12, 0, 0)
                + datetime.timedelta(seconds=10) * i,
            )
            receivables.append(Receivable.objects.get(causal_action=_dps))

        else:
            _stock_right_dismissal = StockRightDismissal.objects.create_manual(
                portfolio=single_portfolio,
                stock_right_security=determined_security,
                dismissed_volume=100 + i,
                total_receivable_amount=(100 + i) * (100 + i),
                datetime=datetime.datetime(2023, 10, 10, 12, 0, 0)
                + datetime.timedelta(seconds=10) * i,
            )
            receivables.append(
                Receivable.objects.get(causal_action=_stock_right_dismissal)
            )

    return receivables
