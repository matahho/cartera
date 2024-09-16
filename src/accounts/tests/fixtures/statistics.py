import datetime

import pytest

from accounts.models import PortfolioManagerStatistics
from securities.models import Security


@pytest.fixture
def portfolio_manager_with_a_lot_of_statistics_data(user):
    for i in range(100):
        PortfolioManagerStatistics.objects.create(
            portfolio_manager=user,
            date=datetime.date(2022, 1, 1) + datetime.timedelta(days=i),
            total_nav=1000 * (1 + i * 0.01) * 100,
            total_nav_minus_commission=1000 * (1 + i * 0.01)
            - (
                1000
                * (1 + i * 0.01)
                * (1 - Security.STOCK_SALE_DEFAULT_COMMISSION_RATE)
            ),
            aum=1000 * (1 + i * 0.01),
            aum_minus_commission=1000 * (1 + i * 0.01)
            - (
                1000
                * (1 + i * 0.01)
                * (1 - Security.STOCK_SALE_DEFAULT_COMMISSION_RATE)
            ),
            value_of_stocks=1000 * (1 + i * 0.01),
            value_of_derivatives=0,
            value_of_receivables=0,
            balance=0,
            twrr=(i * 0.01),
        )
    return user
