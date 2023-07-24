import random
import pytest
from model_bakery import baker

from rest_framework.test import APIClient

"""
    Portfolio CRUD test
"""


@pytest.fixture
def user():
    user = baker.make('accounts.User')

    return user


@pytest.fixture
def api_client(user):
    api_client = APIClient()
    api_client.force_authenticate(user=user)

    return api_client


@pytest.fixture
def not_permitted_api_client():
    api_client = APIClient()

    return api_client


@pytest.fixture
def portfolios(user):
    portfolios = []
    for i in range(10):
        portfolios.append(
            baker.make('portfolio.Portfolio', name='porfto' + str(i), balance=100 * random.random(),
                       user=user, user_id=user.id)
        )

    return portfolios


class TestPortfolio:

    @pytest.mark.django_db()
    def test_getPortfolioList_noCondition_shouldPass(self, api_client, portfolios):
        response = api_client.get('/api/v1/portfolio/')

        assert response.status_code == 200
        assert len(response.data) == 10

    @pytest.mark.django_db()
    def test_getPortfolioList_noAuthentication_shouldFail(self, not_permitted_api_client, portfolios):
        response = not_permitted_api_client.get('/api/v1/portfolio/')

        assert response.status_code == 403

    @pytest.mark.django_db()
    def test_postPortfolio_creatWithName_shouldPass(self, api_client, portfolios):
        response = api_client.post('/api/v1/portfolio/', data={'name': 'created_portfolio'})

        assert response.status_code == 201

        response = api_client.get('/api/v1/portfolio/')

        assert response.status_code == 200
        assert len(response.data) == 11
        assert response.data[-1]['name'] == 'created_portfolio'

    @pytest.mark.django_db()
    def test_postPortfolio_createWithNameAndBalance_shouldPass(self, api_client, portfolios):
        # we send balance too but API should ignore everything except name,
        # so in the end we must have portfolio with 0 balance
        response = api_client.post('/api/v1/portfolio/', data={
            'name': 'created_portfolio',
            'balance': 4,
            'user_id': 10
        })

        assert response.status_code == 201

        portfolio_id = response.data['id']
        response = api_client.get(f'/api/v1/portfolio/{portfolio_id}/')

        assert response.status_code == 200
        assert response.data['name'] == 'created_portfolio'
        assert response.data['balance'] == 0

    @pytest.mark.django_db()
    def test_putPortfolio_updateWithName_shouldPass(self, api_client, portfolios):
        portfolio_id = portfolios[0].id
        # we also check ignoring of balance in put requests
        response = api_client.put(
            f'/api/v1/portfolio/{portfolio_id}/',
            data={
                'name': 'updated_portfolio',
                'units': 10
            }
        )

        assert response.status_code == 200

        response = api_client.get('/api/v1/portfolio/')

        assert response.status_code == 200
        assert len(response.data) == 10
        assert response.data[-1]['name'] == 'updated_portfolio'
        assert response.data[-1]['units'] == 0
        for i, portfo in enumerate(response.data[:-1]):
            assert portfo['name'] == 'porfto' + str(i + 1)

    @pytest.mark.django_db()
    def test_deletePortfolio_withName_shouldPass(self, api_client, portfolios):
        portfolio_id = portfolios[0].id
        # we also check ignoring of balance in put requests
        response = api_client.delete(
            f'/api/v1/portfolio/{portfolio_id}/',
            data={
                'name': 'portfo0',
            }
        )

        assert response.status_code == 204

        response = api_client.get('/api/v1/portfolio/')

        assert response.status_code == 200
        assert len(response.data) == 9

        for i, portfo in enumerate(response.data):
            assert portfo['name'] == 'porfto' + str(i + 1)
