import datetime
from unittest import mock
from portfolios import statistics_management
import pytest
from rest_framework import status
from rest_framework.reverse import reverse
from actions.deposits.models import Deposit
from core.redis import redis_db
from portfolios.models import PortfolioStatistics


class TestPortfolioPerformanceChart:
    def setup_method(self, method):
        redis_db.flushall()

    @pytest.mark.django_db()
    def test_portfolioWithStatisticsData_callPortfolioPerformanceChartAPI_correctDataReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']

        assert response.headers['X-Chart-Up-To-Date'] == 'updated'
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithStatisticsDataAndACashflow_callPortfolioPerformanceChartAPI_averageCapitalOfPeriodCalculated(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        Deposit.objects.create_manual(
            portfolio=portfolio_with_a_lot_of_statistics_data,
            datetime=datetime.datetime(2022, 1, 1, 7, 0, 0),
            issued_units=100,
            issuance_nav_per_unit=100,
            uuid='f9178356-b180-49fe-b271-1a80275d5e36',
        )
        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioWithStatisticsDataAndACashflow_callPortfolioPerformanceChartAPI_averageCapitalOfPeriodCalculated2(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        Deposit.objects.create_manual(
            portfolio=portfolio_with_a_lot_of_statistics_data,
            datetime=datetime.datetime(2022, 1, 3, 7, 0, 0),
            issued_units=100,
            issuance_nav_per_unit=100,
            uuid='f9178356-b180-49fe-b271-1a80275d5e36',
        )
        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_portfolioHasNoStatisticsData_chartAPICalled_emptyResponseReturned(
        self,
        snapshot,
        single_portfolio,
        api_client_with_auth_header,
    ):
        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': single_portfolio.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        snapshot.assert_match(response_json)

    @pytest.mark.django_db()
    def test_userIsNotManagerOfPortfolio_callPortfolioPerformanceChartAPI_errorReturned(
        self, snapshot, portfolio_with_a_lot_of_statistics_data, random_ass_api_client
    ):
        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = random_ass_api_client.get(performance_chart_url)
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithStatisticsData_callPortfolioPerformanceChartAPIWithDateFilter_correctDataReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-list',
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
        assert response.headers['X-Chart-Up-To-Date'] == 'none'

    @pytest.mark.django_db()
    def test_portfolioWithStatisticsData_callPortfolioPerformanceChartAPIWithStartAndEndDateFilter_correctDataReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-list',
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
        assert response.headers['X-Chart-Up-To-Date'] == 'none'

    @pytest.mark.django_db()
    @mock.patch('time.time')
    def test_marketIndexRetrievedFromAPI_performanceAPICalledAgain_TTLCacheHited(
        self,
        mocked_time,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        mocked_time.return_value = 1_723_378_825
        performance_chart_url = (
            reverse(
                'portfolios:performance-list',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(2022, 1, 10)}&end_date={datetime.date(2022, 1, 12)}'
        )

        response = api_client_with_auth_header.get(performance_chart_url)

        response2 = api_client_with_auth_header.get(performance_chart_url)

        assert response2.json() == response.json()

    @pytest.mark.django_db()
    @mock.patch('time.time')
    def test_marketIndexRetrievedFromAPI_performanceAPICalledAgainAfterADay_TTLCacheStillExists(
        self,
        mocked_time,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        mocked_time.return_value = 1_723_378_825

        performance_chart_url = (
            reverse(
                'portfolios:performance-list',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(2022, 1, 10)}&end_date={datetime.date(2022, 1, 12)}'
        )

        response = api_client_with_auth_header.get(performance_chart_url)

        mocked_time.return_value = 1_723_378_825 + (24 * 3600)
        response2 = api_client_with_auth_header.get(performance_chart_url)

        assert response2.json() == response.json()

    @pytest.mark.django_db()
    def test_portfolioStatisticsIsUpdating_callPortfolioPerformanceChartAPI_isUpdatingReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        first_statistics = (
            PortfolioStatistics.objects.filter(
                portfolio=portfolio_with_a_lot_of_statistics_data
            )
            .order_by('modified')
            .first()
        )
        first_statistics.modified = datetime.datetime.now()
        first_statistics.save()

        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']

        assert response.headers['X-Chart-Up-To-Date'] == 'not_updated'

    @pytest.mark.django_db()
    def test_portfolioStatisticsCalculationIsQueued_callPortfolioPerformanceChartAPI_isUpdatingReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        statistics_management.add_date_to_portfolio_statistics_recalculation(
            portfolio_uuid=portfolio_with_a_lot_of_statistics_data.uuid,
            date=datetime.date.today(),
        )

        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']

        assert response.headers['X-Chart-Up-To-Date'] == 'not_updated'

    @pytest.mark.django_db()
    def test_portfolioStatisticsIsNotCompletedInTheMiddleOfThePeriod_callPortfolioPerformanceChart_notUpdatedReturned(
        self,
        snapshot,
        portfolio_with_a_lot_of_statistics_data,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        PortfolioStatistics.objects.filter(date=datetime.date(2022, 1, 20)).delete()

        performance_chart_url = reverse(
            'portfolios:performance-list',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        response_json = response.json()
        for item in response_json:
            del item['market_index_return']
            del item['market_index_return_of_period']

        assert response.headers['X-Chart-Up-To-Date'] == 'not_updated'
