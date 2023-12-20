import datetime

import pytest
from model_bakery import baker

from balance.models import BalanceChange
from portfolios.models import PortfolioStatistics
from securities.models import SecurityChange, SecurityAggregation
from units.models import UnitsChange


@pytest.fixture
def portfolios(user):
    portfolios = []
    for i in range(5):
        portfolios.append(
            baker.make(
                'portfolios.Portfolio',
                name='porfto' + str(i),
                portfolio_manager=user,
                uuid=f'f9a81ad9-3a66-4a30-879d-d2aaa58bd40{i}',
            )
        )

    return portfolios


@pytest.fixture
def single_portfolio(user):
    portfolio = baker.make(
        'portfolios.Portfolio',
        name='porfto',
        portfolio_manager=user,
        uuid='f9a81ad9-3a66-4a30-879d-d2aaa58bd3ff',
    )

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
def portfolio_with_statistics_data(
    single_portfolio, industry_one_security, industry_two_security
):
    PortfolioStatistics.objects.create(
        portfolio=single_portfolio,
        date=datetime.date(2023, 1, 1),
        units=100,
        nav_per_unit=1000,
        aum=1000,
        return_rate=0.1,
    )
    PortfolioStatistics.objects.create(
        portfolio=single_portfolio,
        date=datetime.date(2023, 1, 2),
        units=100,
        nav_per_unit=1050,
        aum=1050,
        return_rate=0.15,
    )
    SecurityAggregation.objects.create(
        security=industry_one_security,
        total_tradable_volume=1000,
        total_non_tradable_volume=0,
        portfolio=single_portfolio,
    )
    SecurityAggregation.objects.create(
        security=industry_two_security,
        total_tradable_volume=1000,
        total_non_tradable_volume=0,
        portfolio=single_portfolio,
    )
    return single_portfolio


@pytest.fixture
def portfolio_with_a_lot_of_statistics_data(single_portfolio):
    for i in range(100):
        PortfolioStatistics.objects.create(
            portfolio=single_portfolio,
            date=datetime.date(2022, 1, 1) + datetime.timedelta(days=i),
            units=100,
            nav_per_unit=1000 * (1 + i * 0.01),
            aum=1000 * (1 + i * 0.01),
            return_rate=0 + (i * 0.01),
        )
    return single_portfolio
