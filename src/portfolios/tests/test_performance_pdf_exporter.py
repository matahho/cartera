import datetime
from unittest import mock
import pytest
import pytz
from rest_framework import status
from rest_framework.reverse import reverse

from portfolios.api.v1.serializers.portfolio_performance import (
    PortfolioPerformanceWithAllMarketIndicesSerializer,
)
from portfolios.exporters.performance_pdf_exporter import PerformancePDFExporter
from portfolios.models import PortfolioStatistics


@pytest.mark.skip()
class TestPerformancePDFExporter:
    @pytest.mark.django_db()
    def test_portfolioWithStatisticsDataExists_tryToExportThemIntoPDF_exportedCorrectly(
        self, portfolio_with_a_lot_of_statistics_data, single_portfolio, snapshot
    ):
        filtered_qs = PortfolioStatistics.objects.filter(portfolio=single_portfolio)
        serializer = PortfolioPerformanceWithAllMarketIndicesSerializer(
            filtered_qs, many=True
        )
        exporter = PerformancePDFExporter(
            serialized_data=serializer.data, title='', return_rate_formula='mwrr'
        )

        formatted_data = exporter.get_formatted_data()
        snapshot.assert_match(formatted_data)

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyStatistics_tryToExportThemIntoPDF_emptyPDFEportedCorrectly(
        self, single_portfolio, snapshot
    ):
        filtered_qs = PortfolioStatistics.objects.filter(portfolio=single_portfolio)
        serializer = PortfolioPerformanceWithAllMarketIndicesSerializer(
            filtered_qs, many=True
        )
        exporter = PerformancePDFExporter(
            serialized_data=serializer.data, title='', return_rate_formula='mwrr'
        )

        formatted_data = exporter.get_formatted_data()
        snapshot.assert_match(formatted_data)


@pytest.mark.skip()
class TestPerformancePDFExporterAPI:
    @pytest.mark.django_db()
    def test_portfolioWithPerformanceChartExists_performanceChartExportAPICalled_responseReturnedWithoutError(
        self,
        snapshot,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-pdf-export',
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
            == 'attachment; filename="Performance-Report-from-1369-07-18-to-1409-09-19.pdf"'
        )

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_performanceChartPDFExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        single_portfolio,
        portfolio_with_a_lot_of_statistics_data,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-pdf-export',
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
    def test_portfolioExists_performanceChartPDFExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
    ):
        performance_chart_url = (
            reverse(
                'portfolios:performance-pdf-export',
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
    def test_portfolioWithStatistics_callPerformanceChartPDFExportAPIWithoutSpecifingDate_statisticReturnedWithoutError(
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
            'portfolios:performance-pdf-export',
            kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
        )
        response = api_client_with_auth_header.get(
            performance_chart_url,
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Performance-Report-to-1402-07-09.pdf"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_statisticsExists_performanceChartPDFExportAPICalledWithoutSpecifingEndDate_statisticsReturnedWithoutError(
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
                'portfolios:performance-pdf-export',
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
            == 'attachment; filename="Performance-Report-from-1388-10-11-to-1402-08-10.pdf"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_statisticsExist_callPerformanceChartPDFExportAPIWithoutSpecifingStartDate_statisticsReturnedWithoutError(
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
                'portfolios:performance-pdf-export',
                kwargs={'portfolio_uuid': portfolio_with_a_lot_of_statistics_data.uuid},
            )
            + f'?end_date={datetime.date(2010, 1, 1)}'
        )
        response = api_client_with_auth_header.get(performance_chart_url)
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Performance-Report-to-1388-10-11.pdf"'
        )
