import pytest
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
