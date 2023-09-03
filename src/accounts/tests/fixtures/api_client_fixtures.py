import pytest
from rest_framework.test import APIClient


@pytest.fixture
def api_client(portfolio_manager):
    api_client = APIClient()
    api_client.force_authenticate(user=portfolio_manager)

    return api_client


@pytest.fixture
def not_permitted_api_client():
    api_client = APIClient()

    return api_client
