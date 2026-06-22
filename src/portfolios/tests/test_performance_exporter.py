import datetime
from io import BytesIO
from unittest import mock
import pytest
import pytz
from openpyxl.reader.excel import load_workbook
from rest_framework import status
from rest_framework.reverse import reverse

from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceWithAllMarketIndicesSerializer,
)
from portfolios.exporters.performance_excel_exporter import PerformanceExcelExporter
from portfolios.models import PortfolioStatistics


class TestPerformanceExcelExporter:
    @pytest.mark.django_db()
    def test_portfolioWithStatisticsDataExists_tryToExportThemIntoExcel_exportedCorrectly(
        self, portfolio_with_a_lot_of_statistics_data, single_portfolio, snapshot
    ):
        qs = PortfolioStatistics.objects.filter(portfolio=single_portfolio)
        serializer = PortfolioPerformanceWithAllMarketIndicesSerializer(qs, many=True)
        exporter = PerformanceExcelExporter(
            serialized_data=serializer.data, title='', return_rate_formula='twrr'
        )
        formatted_data = exporter.get_formatted_data()
        snapshot.assert_match(formatted_data)

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyStatistics_tryToExportThemIntoExcel_emptyExcelEportedCorrectly(
        self,
        single_portfolio,
    ):
        qs = PortfolioStatistics.objects.filter(portfolio=single_portfolio)
        serializer = PortfolioPerformanceWithAllMarketIndicesSerializer(qs, many=True)
        exporter = PerformanceExcelExporter(
            serialized_data=serializer.data, title='', return_rate_formula='twrr'
        )
        assert exporter.get_formatted_data() == []


class TestPerformanceExcelExporterAPI:
    def assert_excel_row_number(self, response, expected_row_number):
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook.active
        assert sheet.max_row == expected_row_number

    @pytest.mark.django_db()
    def test_portfolioWithPerformanceChartExists_performanceChartExportAPICalled_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-excel-export',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(1990, 10, 10)}&end_date={datetime.date(2030, 12, 10)}'
        )

        response = api_client_with_auth_header.get(
            performance_chart_url,
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Performance-Report-from-1369-07-18-to-1409-09-19.xlsx"'
        )
        self.assert_excel_row_number(response, 100 + 2 + 4)

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_performanceChartExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        portfolio_with_a_lot_of_statistics_data,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-excel-export',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(1990, 10, 10)}&end_date={datetime.date(2030, 12, 10)}'
        )
        response = random_ass_api_client.get(
            performance_chart_url,
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_performanceChartExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-excel-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + f'?start_date={datetime.date(1990, 10, 10)}&end_date={datetime.date(2030, 12, 10)}'
        )
        response = api_client_with_auth_header.get(
            performance_chart_url,
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithStatistics_callPerformanceChartExportAPIWithoutSpecifingDate_statisticsReturnedSinceFirstObj(
        self,
        mocked_timezone,
        snapshot,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
        receivables,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 10, 1, 12, 0, 0, tzinfo=pytz.utc
        )
        performance_chart_url = reverse(
            'portfolios:performance-excel-export',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(
            performance_chart_url,
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Performance-Report-to-1402-07-09.xlsx"'
        )
        self.assert_excel_row_number(response, 100 + 2 + 4)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_statisticsExists_performanceChartExportAPICalledWithoutSpecifingEndDate_ReturnedUntilToday(
        self,
        mocked_timezone,
        snapshot,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
        receivables,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        performance_chart_url = (
            reverse(
                'portfolios:performance-excel-export',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?start_date={datetime.date(2010, 1, 1)}'
        )

        response = api_client_with_auth_header.get(
            performance_chart_url,
        )

        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Performance-Report-from-1388-10-11-to-1402-08-10.xlsx"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_statisticsExist_callPerformanceChartExportAPIWithoutSpecifingStartDate_ReturnedSinceFirstObjectSinceToday(
        self,
        mocked_timezone,
        snapshot,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
        receivables,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        performance_chart_url = (
            reverse(
                'portfolios:performance-excel-export',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?end_date={datetime.date(2010, 1, 1)}'
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Performance-Report-to-1388-10-11.xlsx"'
        )
