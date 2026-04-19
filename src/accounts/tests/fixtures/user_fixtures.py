import pytest
from model_bakery import baker


@pytest.fixture
def user():
    user = baker.make('accounts.User')
    return user


@pytest.fixture
def users():
    return [baker.make('accounts.User') for _ in range(5)]
