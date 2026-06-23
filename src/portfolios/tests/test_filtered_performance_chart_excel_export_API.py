import datetime
from io import BytesIO
from unittest import mock

import pytest
import pytz
from openpyxl.reader.excel import load_workbook
from rest_framework import status
from rest_framework.reverse import reverse


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date',
    lambda self, x, y: 100,
)
class TestFilteredPerformanceChartExcelExportAPI:
    def assert_excel_row_number(self, response, expected_row_number):
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook.active
        assert sheet.max_row == expected_row_number

    def _create_payload(self, determined_security, start_date=None, end_date=None):
        payload = {
            'excluded_security_ids': [determined_security.enigma_id],
        }
        if start_date:
            payload['start_date'] = start_date
        if end_date:
            payload['end_date'] = end_date
        return payload

    @pytest.mark.django_db()
    def test_portfolioWithFilteredPerformanceChartExists_filteredChartExcelExportAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        source_and_expected_filtered_chart_portfolio,
    ):
        (
            source_portfolio,
            _,
        ) = source_and_expected_filtered_chart_portfolio
        performance_chart_url = (
            reverse(
                'portfolios:filtered-performance-excel-export',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            )
            + '?start_date=2024-01-02&end_date=2024-01-10'
        )

        response = api_client_with_auth_header.post(
            performance_chart_url,
            self._create_payload(
                determined_security=determined_security,
                start_date='2024-01-02',
                end_date='2024-01-10',
            ),
            format='json',
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Filtered-Performance-Chart-Report-from-1402-10-12-to-1402-10-20.xlsx"'
        )
        self.assert_excel_row_number(response, 9 + 2 + 4)

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_filteredPerformanceChartExcelExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        portfolios,
        determined_security,
        securities,
        source_and_expected_filtered_chart_portfolio,
    ):
        (
            source_portfolio,
            _,
        ) = source_and_expected_filtered_chart_portfolio
        performance_chart_url = (
            reverse(
                'portfolios:filtered-performance-excel-export',
                kwargs={'portfolio_uuid': source_portfolio.uuid},
            )
            + '?start_date=2024-01-02&end_date=2024-01-10'
        )
        response = random_ass_api_client.post(
            performance_chart_url,
            self._create_payload(
                determined_security=determined_security,
                start_date='2024-01-02',
                end_date='2024-01-10',
            ),
            format='json',
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_filteredPerformanceChartExcelExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        determined_security,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:filtered-performance-excel-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + '?start_date=2024-01-02&end_date=2024-01-10'
        )
        response = api_client_with_auth_header.post(
            performance_chart_url,
            self._create_payload(
                determined_security=determined_security,
                start_date='2024-01-02',
                end_date='2024-01-10',
            ),
            format='json',
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    @mock.patch('portfolios.api.v1.views.filtered_performance_chart.timezone.now')
    def test_filteredPerformanceChartExists_callExcelExportAPIWithoutSpecifingDate_statisticsReturnedSinceFirstObj(
        self,
        mocked_view_timezone,
        mocked_django_timezone,
        api_client_with_auth_header,
        portfolios,
        determined_security,
        securities,
        coin_and_usd_cache_get_range_mocked,
        market_indices_get_range_mocked,
        source_and_expected_filtered_chart_portfolio,
    ):
        mocked_now = datetime.datetime(2024, 1, 10, 12, 0, 0, tzinfo=pytz.utc)
        mocked_view_timezone.return_value = mocked_now
        mocked_django_timezone.return_value = mocked_now
        (
            source_portfolio,
            _,
        ) = source_and_expected_filtered_chart_portfolio
        performance_chart_url = reverse(
            'portfolios:filtered-performance-excel-export',
            kwargs={'portfolio_uuid': source_portfolio.uuid},
        )
        response = api_client_with_auth_header.post(
            performance_chart_url,
            self._create_payload(determined_security=determined_security),
            format='json',
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Filtered-Performance-Chart-Report-to-1402-10-20.xlsx"'
        )
        self.assert_excel_row_number(response, 374 + 2 + 4)
