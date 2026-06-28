import datetime
from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from portfolios.tasks import recalculate_portfolio_statistics_from_a_date


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date',
    lambda self, x, y: 100,
)
class TestFilteredPerformanceChartAPIView:

    @pytest.mark.django_db()
    def test_excludedStockExists_callFilteredPerformanceChartAPI_chartMatchesEquivalentManualWhatIfPortfolio(
        self,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
        snapshot,
    ):
        source_portfolio, expected_portfolio = (
            source_and_expected_filtered_chart_portfolio
        )

        request_payload = {
            'start_date': '2024-01-02',
            'end_date': '2024-01-10',
            'excluded_security_ids': [determined_security.enigma_id],
        }

        source_response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            request_payload,
            format='json',
        )
        expected_response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': expected_portfolio.uuid},
            ),
            request_payload,
            format='json',
        )

        assert source_response.status_code == status.HTTP_200_OK
        assert expected_response.status_code == status.HTTP_200_OK
        assert source_response.headers['X-Chart-Up-To-Date'] == 'none'
        assert expected_response.headers['X-Chart-Up-To-Date'] == 'none'
        assert source_response.data == expected_response.data
        assert snapshot == source_response.content

    @pytest.mark.django_db()
    def test_portfolioHasNoData_callFilteredPerformanceChartAPI_emptyResponseReturned(
        self,
        single_portfolio,
        determined_security,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-02',
                'end_date': '2024-01-10',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        assert response.status_code == status.HTTP_200_OK
        assert response.headers['X-Chart-Up-To-Date'] == 'none'
        assert response.json() == []

    @pytest.mark.django_db()
    def test_portfolioWithFilteredData_callFilteredPerformanceChartAPIWithDateFilter_subsetReturned(
        self,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
    ):
        source_portfolio, _ = source_and_expected_filtered_chart_portfolio

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-05',
                'end_date': '2024-01-10',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        response_json = response.json()

        assert response.status_code == status.HTTP_200_OK
        assert response.headers['X-Chart-Up-To-Date'] == 'none'
        assert [item['date'] for item in response_json] == [
            '2024-01-10',
            '2024-01-09',
            '2024-01-08',
            '2024-01-07',
            '2024-01-06',
            '2024-01-05',
        ]

    @pytest.mark.django_db()
    def test_filteredPeriodMwrrMatchesEquivalentManualPortfolioPerformanceChart(
        self,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
    ):
        source_portfolio, expected_portfolio = (
            source_and_expected_filtered_chart_portfolio
        )
        start_date = '2024-01-02'
        end_date = '2024-01-10'

        filtered_response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': start_date,
                'end_date': end_date,
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )
        recalculate_portfolio_statistics_from_a_date(
            expected_portfolio.id, '2023-01-01'
        )
        expected_response = api_client_with_auth_header.get(
            reverse(
                'portfolios:performance-list',
                kwargs={'portfolio_uuid': expected_portfolio.uuid},
            )
            + f'?start_date={start_date}&end_date={end_date}'
        )
        assert filtered_response.status_code == status.HTTP_200_OK
        assert expected_response.status_code == status.HTTP_200_OK
        assert filtered_response.data == expected_response.data

    @pytest.mark.django_db()
    def test_startDateNotProvided_callFilteredPerformanceChartAPI_defaultPortfolioStartDateUsed(
        self,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
    ):
        source_portfolio, _ = source_and_expected_filtered_chart_portfolio

        response_without_start_date = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'end_date': '2024-01-10',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )
        response_with_explicit_start_date = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2023-01-01',
                'end_date': '2024-01-10',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        assert response_without_start_date.status_code == status.HTTP_200_OK
        assert response_without_start_date.headers['X-Chart-Up-To-Date'] == 'none'
        assert (
            response_without_start_date.json()
            == response_with_explicit_start_date.json()
        )

    @pytest.mark.django_db()
    @mock.patch('portfolios.api.v1.views.filtered_performance_chart.timezone.now')
    def test_endDateNotProvided_callFilteredPerformanceChartAPI_defaultTodayUsed(
        self,
        mocked_now,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
    ):
        mocked_now.return_value = datetime.datetime(2024, 1, 10, 12, 0, 0)
        source_portfolio, _ = source_and_expected_filtered_chart_portfolio

        response_without_end_date = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-05',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )
        response_with_explicit_end_date = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-05',
                'end_date': '2024-01-10',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        assert response_without_end_date.status_code == status.HTTP_200_OK
        assert response_without_end_date.headers['X-Chart-Up-To-Date'] == 'none'
        assert (
            response_without_end_date.json() == response_with_explicit_end_date.json()
        )

    @pytest.mark.django_db()
    @mock.patch('portfolios.filtered_performance_chart_calculator.timezone.now')
    def test_futureEndDateProvided_callFilteredPerformanceChartAPI_todayUsed(
        self,
        mocked_now,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
    ):
        mocked_now.return_value = datetime.datetime(2024, 1, 10, 12, 0, 0)
        source_portfolio, _ = source_and_expected_filtered_chart_portfolio

        response_with_future_end_date = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-05',
                'end_date': '2024-02-01',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )
        response_with_today_end_date = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-05',
                'end_date': '2024-01-10',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        assert response_with_future_end_date.status_code == status.HTTP_200_OK
        assert response_with_future_end_date.headers['X-Chart-Up-To-Date'] == 'none'
        assert (
            response_with_future_end_date.json() == response_with_today_end_date.json()
        )

    @pytest.mark.django_db()
    @mock.patch('portfolios.filtered_performance_chart_calculator.timezone.now')
    def test_startDateInTheFuture_callFilteredPerformanceChartAPI_emptyResponseReturned(
        self,
        mocked_now,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
        snapshot,
    ):
        mocked_now.return_value = datetime.datetime(2024, 1, 10, 12, 0, 0)
        source_portfolio, _ = source_and_expected_filtered_chart_portfolio

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-15',
                'end_date': '2024-02-01',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert snapshot == response.content

    @pytest.mark.django_db()
    @mock.patch('portfolios.filtered_performance_chart_calculator.timezone.now')
    def test_startGreaterThanEndDate_callFilteredPerformanceChartAPI_emptyResponseReturned(
        self,
        mocked_now,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
        snapshot,
    ):
        mocked_now.return_value = datetime.datetime(2024, 1, 10, 12, 0, 0)
        source_portfolio, _ = source_and_expected_filtered_chart_portfolio

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            {
                'start_date': '2023-02-15',
                'end_date': '2023-02-01',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert snapshot == response.content

    @pytest.mark.django_db()
    def test_filteredPerformanceChartAPICalledTwice_sameDataReturned(
        self,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        api_client_with_auth_header,
        source_and_expected_filtered_chart_portfolio,
    ):
        source_portfolio, _ = source_and_expected_filtered_chart_portfolio
        payload = {
            'start_date': '2024-01-05',
            'end_date': '2024-01-07',
            'excluded_security_ids': [determined_security.enigma_id],
        }

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            payload,
            format='json',
        )
        response2 = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            ),
            payload,
            format='json',
        )

        assert response2.status_code == status.HTTP_200_OK
        assert response2.json() == response.json()

    @pytest.mark.django_db()
    def test_excludedSecurityIdsNotProvided_callFilteredPerformanceChartAPI_errorReturned(
        self,
        single_portfolio,
        api_client_with_auth_header,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-02',
                'end_date': '2024-01-10',
            },
            format='json',
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data == {
            'excluded_security_ids': [mock.ANY],
        }

    @pytest.mark.django_db()
    def test_userHasNoPortfolioAccess_callFilteredPerformanceChartAPI_notFoundReturned(
        self,
        single_portfolio,
        determined_security,
        random_ass_api_client,
    ):
        response = random_ass_api_client.post(
            reverse(
                'portfolios:filtered-performance-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            {
                'start_date': '2024-01-02',
                'end_date': '2024-01-10',
                'excluded_security_ids': [determined_security.enigma_id],
            },
            format='json',
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
