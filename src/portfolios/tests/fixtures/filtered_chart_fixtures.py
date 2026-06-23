import datetime

import pytest

from actions.buys.models import Buy
from actions.deposits.models import Deposit
from actions.sales.models import Sale
from actions.withdrawals.models import Withdrawal
from portfolios.models.fiscal_year import PortfolioFiscalYear


@pytest.fixture
def source_and_expected_filtered_chart_portfolio(
    portfolios,
    determined_security,
    securities,
):
    source_portfolio = portfolios[0]
    expected_portfolio = portfolios[1]
    included_security = securities[0]

    for portfolio in [source_portfolio, expected_portfolio]:
        PortfolioFiscalYear.objects.create(
            portfolio=portfolio,
            start_date=datetime.date(2024, 1, 1),
            end_date=datetime.date(2024, 12, 31),
        )
        Deposit.objects.create_manual(
            portfolio=portfolio,
            datetime=datetime.datetime(2023, 1, 1, 10, 0, 0),
            issuance_nav_per_unit=1_000,
            issued_units=1_000,
        )
        Buy.objects.create_manual(
            portfolio=portfolio,
            security=included_security,
            volume=100,
            inoperative_price=100,
            total_value=10_000,
            datetime=datetime.datetime(2023, 2, 1, 10, 0, 0),
        )
        Deposit.objects.create_manual(
            portfolio=portfolio,
            datetime=datetime.datetime(2023, 6, 1, 10, 0, 0),
            issuance_nav_per_unit=1_000,
            issued_units=100,
        )
        Sale.objects.create_manual(
            portfolio=portfolio,
            security=included_security,
            volume=40,
            inoperative_price=110,
            total_value=4_400,
            datetime=datetime.datetime(2023, 12, 30, 10, 0, 0),
        )

    excluded_buy = Buy.objects.create_manual(
        portfolio=source_portfolio,
        security=determined_security,
        volume=3_000,
        inoperative_price=100,
        total_value=300_000,
        datetime=datetime.datetime(2024, 1, 2, 10, 0, 0),
    )
    excluded_sale = Sale.objects.create_manual(
        portfolio=source_portfolio,
        security=determined_security,
        volume=1_000,
        inoperative_price=120,
        total_value=120_000,
        datetime=datetime.datetime(2024, 1, 5, 10, 0, 0),
    )

    Withdrawal.objects.create_manual(
        portfolio=expected_portfolio,
        redemption_nav_per_unit=1,
        redeemed_units=excluded_buy.total_value,
        datetime=excluded_buy.datetime,
    )
    Deposit.objects.create_manual(
        portfolio=expected_portfolio,
        issuance_nav_per_unit=excluded_sale.total_value,
        issued_units=1,
        datetime=excluded_sale.datetime,
    )

    return source_portfolio, expected_portfolio
