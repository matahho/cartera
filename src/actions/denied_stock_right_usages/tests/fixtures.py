import datetime

import pytest

from actions.denied_stock_right_usages.models import DeniedStockRightUsage


@pytest.fixture
def denied_stock_right_usages(
    stock_right_security_with_original_security, determined_security, single_portfolio
):
    return DeniedStockRightUsage.objects.create_manual(
        original_security=determined_security,
        stock_right_security=stock_right_security_with_original_security,
        used_volume=1000,
        portfolio=single_portfolio,
        datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        uuid='25399f7c-b7e7-4add-8d04-f3ab3e84a206',
    )
