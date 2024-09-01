from unittest import mock

import pytest
from model_bakery import baker
from rest_framework.test import APIClient
from rest_framework_simplejwt.tokens import RefreshToken


@pytest.fixture
def api_client_with_auth_header(user):
    api_client = APIClient()
    refresh_token = RefreshToken.for_user(user)
    api_client.defaults['HTTP_AUTHORIZATION'] = 'Bearer ' + str(
        refresh_token.access_token
    )

    return api_client


@pytest.fixture
def random_ass_api_client():
    new_user = baker.make('accounts.User')
    api_client = APIClient()
    refresh_token = RefreshToken.for_user(new_user)
    api_client.defaults['HTTP_AUTHORIZATION'] = 'Bearer ' + str(
        refresh_token.access_token
    )
    return api_client


@pytest.fixture
def random_ass_api_client_and_his_portfolio():
    new_user = baker.make('accounts.User')
    portfolio = baker.make('portfolios.Portfolio', portfolio_manager=new_user)
    api_client = APIClient()
    refresh_token = RefreshToken.for_user(new_user)
    api_client.defaults['HTTP_AUTHORIZATION'] = 'Bearer ' + str(
        refresh_token.access_token
    )
    return {'api_client': api_client, 'portfolio': portfolio}


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture
