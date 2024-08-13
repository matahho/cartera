import datetime
from unittest import mock
import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient
from actions.models import BaseAction
from core.redis import redis_db
from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceSerializer,
)
from portfolios.models import PortfolioStatistics


class TestPortfolioPerformanceChart:
    def setup_method(self, method):
        redis_db.flushall()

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
            del item['market_index_return_of_period']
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
            del item['market_index_return_of_period']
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
            del item['market_index_return_of_period']
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithoutStatisticsData_serializePerformance_serializerStartDateIsFirstActionDate(
        self,
        portfolio_with_change_data,
    ):
        portfolio_stat = PortfolioStatistics(
            portfolio=portfolio_with_change_data,
            date=datetime.date(2022, 2, 14),
            units=100,
            nav_per_unit=1000,
            total_nav=1000,
            aum=1000,
            value_of_receivables=0,
            twrr=1.01,
            mwrr=1.01,
        )

        first_action = BaseAction.objects.filter(
            portfolio=portfolio_stat.portfolio
        ).first()
        serializer = PortfolioPerformanceSerializer(instance=portfolio_stat)
        assert (
            serializer._get_start_date_of_chart(portfolio_stat.portfolio)
            == first_action.datetime.date()
        )

    @pytest.mark.django_db()
    @mock.patch('time.time')
    def test_marketIndexRetrievedFromAPI_performanceAPICalledAgain_TTLCacheHited(
        self,
        mocked_time,
        portfolio_with_a_lot_of_statistics_data,
        api_client_with_auth_header,
    ):
        mocked_time.return_value = 1_723_378_825
        performance_chart_url = (
            reverse(
                'portfolios:performance',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(2022, 1, 10)}&end_date={datetime.date(2022, 1, 12)}'
        )

        response = api_client_with_auth_header.get(performance_chart_url)

        response2 = api_client_with_auth_header.get(performance_chart_url)

        assert response2.json() == response.json()

    @pytest.mark.django_db()
    @mock.patch('time.time')
    def test_marketIndexRetrievedFromAPI_performanceAPICalledAgainAfterADay_TTLCacheCleared(
        self,
        mocked_time,
        portfolio_with_a_lot_of_statistics_data,
        api_client_with_auth_header,
    ):
        mocked_time.return_value = 1_723_378_825

        performance_chart_url = (
            reverse(
                'portfolios:performance',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(2022, 1, 10)}&end_date={datetime.date(2022, 1, 12)}'
        )

        response = api_client_with_auth_header.get(performance_chart_url)

        mocked_time.return_value = 1_723_378_825 + (24 * 3600)
        response2 = api_client_with_auth_header.get(performance_chart_url)

        assert response2.json() != response.json()
