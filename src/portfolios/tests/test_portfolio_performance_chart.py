import datetime

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient


class TestPortfolioPerformanceChart:
    @pytest.mark.django_db()
    def test_portfolioWithStatisticsData_callPortfolioPerformanceChartAPI_correctDataReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        api_client_with_auth_header,
    ):
        performance_chart_url = reverse(
            'portfolios:performance',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_userIsNotManagerOfPortfolio_callPortfolioPerformanceChartAPI_errorReturned(
        self, snapshot, portfolio_with_a_lot_of_statistics_data
    ):
        new_user = baker.make('accounts.User')
        api_client = APIClient()
        api_client.force_authenticate(user=new_user)
        performance_chart_url = reverse(
            'portfolios:performance',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client.get(performance_chart_url)
        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithStatisticsData_callPortfolioPerformanceChartAPIWithDateFilter_correctDataReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        api_client_with_auth_header,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(2022, 1, 10)}'
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithStatisticsData_callPortfolioPerformanceChartAPIWithStartAndEndDateFilter_correctDataReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        api_client_with_auth_header,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(2022, 1, 10)}&end_date={datetime.date(2022, 1, 12)}'
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
        snapshot.assert_match(response_json)
