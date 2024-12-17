import datetime

import pytest

from actions.dps.models import DPS
from actions.stock_right_dismissals.models import StockRightDismissal
from receivables.models import Receivable
from securities.models import SecurityChange


@pytest.fixture
def dummy_dps_action(single_portfolio, determined_security):
    dps = DPS.objects.create_manual(
        portfolio=single_portfolio,
        security=determined_security,
        dividend_per_share=100,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        share_count=10,
    )
    Receivable.objects.filter(causal_action=dps).delete()
    return dps


@pytest.fixture
def receivable(
    single_portfolio, dummy_action, stock_right_security_with_original_security
):
    SecurityChange.objects.create(
        datetime=datetime.datetime(2023, 1, 20, 11, 0, 0),
        portfolio=single_portfolio,
        security=stock_right_security_with_original_security,
        action=dummy_action,
        volume_change=1,
    )
    dismissal = StockRightDismissal.objects.create_manual(
        total_receivable_amount=72638 * 0.2923,
        dismissed_volume=1,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        stock_right_security=stock_right_security_with_original_security,
    )
    receivable_ = Receivable.objects.get(causal_action=dismissal)
    return receivable_


@pytest.fixture
def receivables(single_portfolio, determined_security):
    receivables = []
    for i in range(10):
        _stock_right_dismissal = StockRightDismissal.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=determined_security,
            dismissed_volume=100 + i,
            total_receivable_amount=(100 + i) * (100 + i),
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0)
            + datetime.timedelta(seconds=10) * i,
        )
        receivables.append(Receivable.objects.get(causal_action=_stock_right_dismissal))

    return receivables
