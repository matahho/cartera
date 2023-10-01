import pytest

from rest_framework.reverse import reverse

pytest_plugins = [
    'portfolio.tests.fixtures.portfolio_fixtures',
    'accounts.tests.fixtures.api_client_fixtures',
    'accounts.tests.fixtures.user_fixtures',
]


"""
    Portfolio CRUD test
"""


class TestPortfolioAPI:
    @pytest.mark.django_db()
    def test_getPortfolioList_noCondition_shouldPass(self, api_client, portfolios):
        response = api_client.get(reverse('portfolio:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5

    @pytest.mark.django_db()
    def test_getPortfolioList_noAuthentication_shouldFail(
        self, not_permitted_api_client, portfolios
    ):
        response = not_permitted_api_client.get(reverse('portfolio:portfolio-list'))

        assert response.status_code == 403

    @pytest.mark.django_db()
    def test_postPortfolio_createWithName_shouldPass(self, api_client, portfolios):
        response = api_client.post(
            reverse('portfolio:portfolio-list'), data={'name': 'created_portfolio'}
        )

        assert response.status_code == 201

        response = api_client.get(reverse('portfolio:portfolio-list'))
        assert response.status_code == 200
        assert len(response.data) == 6
        assert response.data[0]['name'] == 'created_portfolio'

    @pytest.mark.django_db()
    def test_postPortfolio_createWithNameAndBalance_shouldPass(
        self, api_client, portfolios
    ):
        # we send balance too but API should ignore everything except name,
        # so in the end we must have portfolio with 0 balance
        response = api_client.post(
            reverse('portfolio:portfolio-list'),
            data={'name': 'created_portfolio', 'balance': 4, 'user_id': 10},
        )

        assert response.status_code == 201

        portfolio_uuid = response.data['uuid']
        response = api_client.get(
            f'{reverse("portfolio:portfolio-list")}{portfolio_uuid}/'
        )

        assert response.status_code == 200
        assert response.data['name'] == 'created_portfolio'

    @pytest.mark.django_db()
    def test_putPortfolio_updateWithName_shouldPass(self, api_client, portfolios):
        portfolio_uuid = portfolios[0].uuid
        # we also check ignoring of balance in put requests
        response = api_client.put(
            f'{reverse("portfolio:portfolio-list")}{portfolio_uuid}/',
            data={'name': 'updated_portfolio', 'units': 10},
        )

        assert response.status_code == 200

        response = api_client.get(reverse('portfolio:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5
        assert response.data[-1]['name'] == 'updated_portfolio'
        for i, portfo in enumerate(response.data[:-1]):
            assert portfo['name'] == f'porfto{4 - i}'

    @pytest.mark.django_db()
    def test_deletePortfolio_withName_shouldPass(self, api_client, portfolios):
        portfolio_uuid = portfolios[0].uuid
        # we also check ignoring of balance in put requests
        response = api_client.delete(
            f'{reverse("portfolio:portfolio-list")}{portfolio_uuid}/',
        )

        assert response.status_code == 204

        response = api_client.get(reverse('portfolio:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 4

        for i, portfo in enumerate(response.data):
            assert portfo['name'] == f'porfto{4-i}'
