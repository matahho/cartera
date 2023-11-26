import pytest
from rest_framework.reverse import reverse

from portfolio.models import Portfolio
from securities.models import SecurityAggregation


class TestPortfolioAPI:
    @pytest.mark.django_db()
    def test_getPortfolioList_noCondition_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        response = api_client_with_auth_header.get(reverse('portfolio:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5

    @pytest.mark.django_db()
    def test_postPortfolio_createWithName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolio:portfolio-list'), data={'name': 'created_portfolio'}
        )

        assert response.status_code == 201

        response = api_client_with_auth_header.get(reverse('portfolio:portfolio-list'))
        assert response.status_code == 200
        assert len(response.data) == 6
        assert response.data[0]['name'] == 'created_portfolio'

    @pytest.mark.django_db()
    def test_postPortfolio_createPortfolioManagerAsInput_portfolioManagerInputIgnored(
        self,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolio:portfolio-list'),
            data={'name': 'created_portfolio', 'portfolio_manager': 2},
        )

        assert response.status_code == 201

        api_client_with_auth_header.get(reverse('portfolio:portfolio-list'))
        assert Portfolio.objects.first().portfolio_manager == user

    @pytest.mark.django_db()
    def test_postPortfolio_createWithExistingName_errorReturned(
        self, api_client_with_auth_header, portfolios, snapshot
    ):
        response = api_client_with_auth_header.post(
            reverse('portfolio:portfolio-list'), data={'name': portfolios[0].name}
        )

        assert response.status_code == 400
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_putPortfolio_updateWithName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.put(
            f'{reverse("portfolio:portfolio-list")}{portfolio_uuid}/',
            data={'name': 'updated_portfolio'},
        )

        assert response.status_code == 200

        response = api_client_with_auth_header.get(reverse('portfolio:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 5
        assert response.data[-1]['name'] == 'updated_portfolio'
        for i, portfo in enumerate(response.data[:-1]):
            assert portfo['name'] == f'porfto{4 - i}'

    @pytest.mark.django_db()
    def test_deletePortfolio_withName_shouldPass(
        self, api_client_with_auth_header, portfolios
    ):
        portfolio_uuid = portfolios[0].uuid
        response = api_client_with_auth_header.delete(
            f'{reverse("portfolio:portfolio-list")}{portfolio_uuid}/',
        )

        assert response.status_code == 204

        response = api_client_with_auth_header.get(reverse('portfolio:portfolio-list'))

        assert response.status_code == 200
        assert len(response.data) == 4

        for i, portfo in enumerate(response.data):
            assert portfo['name'] == f'porfto{4 - i}'

    @pytest.mark.django_db()
    def test_portfolioWithIndustryDistribtuionExists_callPortfolioDetailAPI_correctResponseReturned(
        self,
        industry_one_security,
        industry_two_security,
        single_portfolio,
        api_client_with_auth_header,
        snapshot,
    ):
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

        response = api_client_with_auth_header.get(
            reverse(
                'portfolio:portfolio-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithoutIndustryDistribtuionExists_callPortfolioDetailAPI_correctResponseReturned(
        self,
        single_portfolio,
        api_client_with_auth_header,
        snapshot,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolio:portfolio-detail',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        snapshot.assert_match(response.content)
