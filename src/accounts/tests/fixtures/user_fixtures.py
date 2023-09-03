import pytest
from model_bakery import baker


@pytest.fixture
def portfolio_manager():
    user = baker.make('accounts.User')

    return user

