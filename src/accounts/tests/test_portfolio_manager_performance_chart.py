import datetime

import pytest
from rest_framework.reverse import reverse

from accounts.api.v1.serializers import PortfolioManagerPerformanceSerializer
from accounts.models import PortfolioManagerStatistics
from actions.models import BaseAction


class TestPortfolioManagerPerformanceChart:
    @pytest.mark.django_db()
    def test_portfolioManagerWithStatisticsData_callPortfolioManagerPerformanceChartAPI_correctDataReturned(
        self,
        snapshot,
        portfolio_manager_with_a_lot_of_statistics_data,
        api_client_with_auth_header,
    ):
        performance_chart_url = reverse(
            'accounts:performance-chart',
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioManagerWithData_callPortfolioManagerPerformanceChartAPIWithDateFilter_correctDataReturned(
        self,
        snapshot,
        portfolio_manager_with_a_lot_of_statistics_data,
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

    @pytest.mark.django_db()
    def test_portfolioManagerWithoutStatistics_serializePerformance_serializersStartDateIsFirstActionDate(
        self, portfolio_with_change_data
    ):
        portfolio_manager = portfolio_with_change_data.portfolio_manager

        portfolio_manager_stat = PortfolioManagerStatistics(
            portfolio_manager=portfolio_manager,
            date=datetime.date(2022, 1, 1),
            total_nav=100,
            aum=1000,
            value_of_stocks=1000,
            value_of_derivatives=0,
            value_of_receivables=0,
            balance=0,
            twrr=0.01,
        )
        first_action = BaseAction.objects.filter(
            portfolio__portfolio_manager=portfolio_manager
        ).first()

        serializer = PortfolioManagerPerformanceSerializer(
            instance=portfolio_manager_stat
        )
        assert (
            serializer._get_start_date_of_portfolio(portfolio_manager)
            == first_action.datetime.date()
        )
