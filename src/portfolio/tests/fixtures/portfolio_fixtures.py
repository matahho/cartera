import pytest
from model_bakery import baker


@pytest.fixture
def portfolios(portfolio_manager):
    portfolios = []
    for i in range(5):
        portfolios.append(
            baker.make(
                'portfolio.Portfolio',
                name='porfto' + str(i),
                portfolio_manager=portfolio_manager,
            )
        )

    return portfolios


@pytest.fixture
def single_portfolio(portfolio_manager):
    portfolio = baker.make(
        'portfolio.Portfolio',
        name='porfto',
        portfolio_manager=portfolio_manager,
    )

    return portfolio
