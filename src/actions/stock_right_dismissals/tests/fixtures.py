import datetime

import pytest

from actions.stock_right_dismissals.models import StockRightDismissal


@pytest.fixture
def stock_right_dismissal(
    stock_right_security_with_original_security, single_portfolio
):
    return StockRightDismissal.objects.create_manual(
        receivable_amount_per_share=2000,
        stock_right_security=stock_right_security_with_original_security,
        dismissed_volume=1000,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        uuid='25399f7c-b7e7-4add-8d04-f3ab3e84a203',
    )
