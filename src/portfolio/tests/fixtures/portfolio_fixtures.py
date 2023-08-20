import random

import pytest
from model_bakery import baker


@pytest.fixture
def portfolios(user):
    portfolios = []
    for i in range(5):
        portfolios.append(
            baker.make(
                'portfolio.Portfolio',
                name='porfto' + str(i),
                balance=1000000 * (i + 1),
                user=user,
                user_id=user.id,
                units=100 * (i + 1)
            )
        )

    return portfolios


@pytest.fixture
def single_portfolio(user):
    portfolio = baker.make(
        'portfolio.Portfolio',
        name='porfto',
        balance=100 * random.random(),
        user=user,
        user_id=user.id,
    )

    return portfolio


@pytest.fixture
def portfolio_items(user, portfolios, securities):
    portfolio_items = []
    for i, portfolio in enumerate(portfolios):
        for j in range(5):
            security = securities[j + (i % 2) * 5]
            baker.make(
                'portfolio.PortfolioItem',
                security=security,
                security_id=security.id,
                portfolio=portfolio,
                volume=100,
                is_sold=False
            )

    return portfolio_items
