import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient


class TestPortfolioStatisticsAPI:
    @pytest.mark.django_db()
    def test_portfolioWithSomeStatisticRecords_listAPICalled_listOfStatisticsReturned(
        self,
        snapshot,
        portfolio_with_statistics_data,
        api_client_with_auth_header,
    ):
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': portfolio_with_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_portfolioNotStatistics_listAPICalled_emptyResponseReturned(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
    ):
        statistics_url = reverse(
            'portfolios:statistics', kwargs={'portfolio_uuid': single_portfolio.uuid}
        )
        response = api_client_with_auth_header.get(statistics_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_userIsNotManagerOfPortfolio_listAPICalled_permissionErrorReturned(
        self, snapshot, portfolio_with_statistics_data
    ):
        new_user = baker.make('accounts.User')
        api_client = APIClient()
        api_client.force_authenticate(user=new_user)
        statistics_url = reverse(
            'portfolios:statistics',
            kwargs={'portfolio_uuid': portfolio_with_statistics_data.uuid},
        )
        response = api_client.get(statistics_url)
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN
