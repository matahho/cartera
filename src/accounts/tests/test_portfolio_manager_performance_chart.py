import datetime
import pytest
from rest_framework.reverse import reverse


class TestPortfolioManagerPerformanceChart:
    @pytest.mark.django_db()
    def test_portfolioManagerWithStatisticsData_callPortfolioManagerPerformanceChartAPI_correctDataReturned(
        self,
        snapshot,
        portfolio_manager_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        performance_chart_url = reverse(
            'accounts:performance-chart',
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithNoStatisticsData_callPortfolioManagerPerformanceChartAPI_emptyResponseReturned(
        self,
        snapshot,
        user,
        api_client_with_auth_header,
    ):
        performance_chart_url = reverse(
            'accounts:performance-chart',
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithData_callPortfolioManagerPerformanceChartAPIWithDateFilter_correctDataReturned(
        self,
        snapshot,
        portfolio_manager_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        performance_chart_url = (
            reverse(
                'accounts:performance-chart',
            )
            + f'?start_date={datetime.date(2022, 1, 10)}'
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithData_callPerformanceChartAPIWithStartAndEndDateFilter_correctDataReturned(
        self,
        snapshot,
        portfolio_manager_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        performance_chart_url = (
            reverse(
                'accounts:performance-chart',
            )
            + f'?start_date={datetime.date(2022, 1, 10)}&end_date={datetime.date(2022, 1, 12)}'
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']
        snapshot.assert_match(response_json)
