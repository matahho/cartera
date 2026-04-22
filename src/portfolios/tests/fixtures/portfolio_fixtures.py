import datetime

import pytest
from django.utils.timezone import make_aware
from model_bakery import baker

from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit
from balance.models import BalanceChange
from portfolios.models import PortfolioStatistics
from portfolios.models.fiscal_year import PortfolioFiscalYear
from portfolios.models.portfolio import PortfolioAccess
from portfolios.models.preferences import PortfolioPreferencesLog
from securities.models import SecurityChange
from units.models import UnitsChange


@pytest.fixture(autouse=True)
def clear_preferences_cache():
    PortfolioPreferencesLog.get_default_in_memory.cache_clear()


@pytest.fixture
def portfolios(user):
    portfolios = []
    for i in range(5):
        portfolio = baker.make(
            'portfolios.Portfolio',
            name='porfto' + str(i),
            bourse_code=f'bourse_code{i}',
            portfolio_manager=user,
            uuid=f'f9a81ad9-3a66-4a30-879d-d2aaa58bd40{i}',
        )
        PortfolioAccess.objects.create(
            user=user,
            portfolio=portfolio,
        )
        portfolios.append(portfolio)

    return portfolios


@pytest.fixture
def single_portfolio(user):
    portfolio = baker.make(
        'portfolios.Portfolio',
        name='porfto',
        portfolio_manager=user,
        uuid='f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
        bourse_code='a_bourse_code-x69',
    )
    PortfolioAccess.objects.create(user=user, portfolio=portfolio, has_edit_access=True)

    return portfolio


@pytest.fixture
def read_access_portfolio(user):
    portfolio = baker.make(
        'portfolios.Portfolio',
        name='porfto',
        portfolio_manager=user,
        uuid='f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
        bourse_code='a_bourse_code-x69',
    )
    PortfolioAccess.objects.create(user=user, portfolio=portfolio)

    return portfolio


@pytest.fixture
def portfolio_with_change_data(single_portfolio, securities, dummy_action):
    BalanceChange.objects.create(
        portfolio=single_portfolio,
        action=dummy_action,
        datetime=datetime.datetime(2023, 1, 1, 12, 00, 00),
        change_amount=100_000,
    )
    UnitsChange.objects.create(
        portfolio=single_portfolio,
        action=dummy_action,
        datetime=datetime.datetime(2023, 1, 1, 12, 00, 1),
        volume_change=1000,
    )
    BalanceChange.objects.create(
        portfolio=single_portfolio,
        action=dummy_action,
        datetime=datetime.datetime(2023, 1, 1, 13, 00, 00),
        change_amount=-50_000,
    )
    SecurityChange.objects.create(
        portfolio=single_portfolio,
        action=dummy_action,
        datetime=datetime.datetime(2023, 1, 1, 13, 00, 00),
        volume_change=500,
        is_tradable=True,
        security=securities[0],
    )
    return single_portfolio


@pytest.fixture
def portfolio_with_security_change_data(
    single_portfolio, industry_one_security, industry_two_security, dummy_action
):
    SecurityChange.objects.create(
        security=industry_one_security,
        volume_change=1000,
        is_tradable=True,
        portfolio=single_portfolio,
        action=dummy_action,
        datetime=make_aware(datetime.datetime(2023, 1, 1, 13, 00, 00)),
    )
    SecurityChange.objects.create(
        security=industry_two_security,
        volume_change=1000,
        is_tradable=True,
        portfolio=single_portfolio,
        action=dummy_action,
        datetime=make_aware(datetime.datetime(2023, 1, 1, 13, 00, 00)),
    )
    return single_portfolio


@pytest.fixture
def portfolio_with_a_lot_of_statistics_data(single_portfolio):
    for i in range(100):
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.date(2022, 1, 1) + datetime.timedelta(days=i),
            units=100,
            total_nav=1000 * (1 + i * 0.01) * 100,
            total_nav_minus_commission=1000 * (1 + i * 0.01) * 100,
            aum=1000 * (1 + i * 0.01),
            aum_minus_commission=1000 * (1 + i * 0.01),
            value_of_receivables=0,
            twrr=(1 + i * 0.01),
            mwrr=(1 + i * 0.01),
            average_capital=400 - 2 * i,
        )
    return single_portfolio


@pytest.fixture
def portfolios_with_preferences(portfolios):
    for portfolio in portfolios:
        PortfolioPreferencesLog.objects.create(
            portfolio=portfolio,
            interest_rate=0.8,
        )
    return portfolios


@pytest.fixture
def single_portfolio_with_preferences(single_portfolio):
    PortfolioPreferencesLog.objects.create(
        portfolio=single_portfolio,
        interest_rate=0.8,
    )
    return single_portfolio


@pytest.fixture()
def portfolio_with_owned_securities(securities, single_portfolio):
    SecurityDeposit.objects.create_manual(
        portfolio=single_portfolio,
        deposit_volume=2000,
        deposit_price=2000,
        total_paid_amount=2000 * 2000,
        issuance_nav_per_unit=100,
        security=securities[0],
        datetime=datetime.datetime(2025, 5, 4),
    )
    CapitalRaise.objects.create_manual(
        security=securities[0],
        portfolio=single_portfolio,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=datetime.datetime(2025, 5, 5),
        owned_shares_count_before_raise=2000,
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=900,
        total_value=2000 * 900,
        security=securities[0],
        datetime=datetime.datetime(2025, 5, 6),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[0],
        datetime=datetime.datetime(2025, 5, 7),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[1],
        datetime=datetime.datetime(2025, 5, 4),
    )
    CapitalRaise.objects.create_manual(
        security=securities[1],
        portfolio=single_portfolio,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=datetime.datetime(2025, 5, 5),
        owned_shares_count_before_raise=2000,
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[2],
        datetime=datetime.datetime(2025, 5, 4),
    )
    return single_portfolio


@pytest.fixture
def portfolio_with_fiscal_years(portfolio_with_a_lot_of_statistics_data):
    for i in range(5):
        PortfolioFiscalYear.objects.create(
            portfolio=portfolio_with_a_lot_of_statistics_data,
            start_date=datetime.date(2020 + i, 1, 1),
            end_date=datetime.date(2020 + i, 12, 30),
        )
    return portfolio_with_a_lot_of_statistics_data


@pytest.fixture
def single_portfolio_multiple_users(single_portfolio, users):
    for baked_user in users:
        PortfolioAccess.objects.create(
            user=baked_user,
            portfolio=single_portfolio,
            has_edit_access=True,
            has_view_access=True,
        )
    return users
