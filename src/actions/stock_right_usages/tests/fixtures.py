import datetime

import pytest

from actions.stock_right_usages.models import StockRightUsage


@pytest.fixture
def stock_right_usage(
    stock_right_security_with_original_security, determined_security, single_portfolio
):
    return StockRightUsage.objects.create_manual(
        original_security=determined_security,
        stock_right_security=stock_right_security_with_original_security,
        used_volume=1000,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        uuid='25399f7c-b7e7-4add-8d04-f3ab3e84a206',
    )
