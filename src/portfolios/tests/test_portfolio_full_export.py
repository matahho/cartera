import os
from io import BytesIO
from django.db.models import Q, Sum, Value, FloatField
from django.db.models.functions import Coalesce
from actions.action_exporter import ActionExcelExporter
from actions.models import BaseAction
from portfolios.exporters.performance_exporter import PerformanceExcelExporter
from portfolios.exporters.portfolio_full_exporter import (
    PortfolioFullExcelExporter,
)
from portfolios.exporters.statistics_exporter import StatisticsExcelExporter
from portfolios.models import PortfolioStatistics
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from receivables.models import Receivable
from receivables.receivable_exporter import ReceivableExcelExporter
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices
from securities.option_exporter import OptionExcelExporter
import datetime
import pytz
import pytest
from django.urls import reverse
from django.utils import timezone
from openpyxl import load_workbook
from rest_framework import status
from unittest import mock


class TestPortfolioFullExcelExporter:
    @pytest.mark.django_db()
    def test_someDataExistsOnPortfolio_tryToExportAllPortfoliosData_exportedCorrectly(
        self,
        receivables,
        portfolio_with_a_lot_of_statistics_data,
        single_portfolio,
        all_actions,
    ):
        option_filter = Q(
            security__security_type__in=[
                SecurityTypeChoices.OPTION,
                SecurityTypeChoices.INSURER_OPTION,
            ]
        )
        target_date = timezone.now()
        security_changes = (
            SecurityChange.objects.filter(
                option_filter,
                datetime__lte=target_date,
                portfolio=single_portfolio,
            )
            .distinct('security')
            .select_related('security')
            .prefetch_related('security__option_detail')
        )

        owned_options = [change.security for change in security_changes]

        option_analyzers = [
            PortfolioSecurityAnalyzer(
                target_datetime=target_date,
                security=security,
                portfolio=single_portfolio,
            )
            for security in owned_options
        ]
        for analyzer in option_analyzers:
            analyzer.calculate_all()

        analyzer = PortfolioPerformanceAnalyzer(
            single_portfolio, target_date=target_date
        )

        statistics_obj = PortfolioStatistics(
            portfolio=analyzer.portfolio,
            date=target_date,
            units=analyzer.nav_calculator.units,
            total_nav=analyzer.nav_calculator.total_nav,
            total_nav_minus_commission=analyzer.nav_calculator.total_nav_minus_commission,
            aum=analyzer.nav_calculator.aum,
            aum_minus_commission=analyzer.nav_calculator.aum_minus_commission,
            value_of_stocks=analyzer.nav_calculator.value_of_stocks,
            value_of_derivatives=analyzer.nav_calculator.value_of_derivatives,
            twrr=analyzer.twrr,
            mwrr=analyzer.mwrr,
            monthly_mwrr=analyzer.monthly_mwrr,
            monthly_twrr=analyzer.monthly_twrr,
            annual_mwrr=analyzer.annual_mwrr,
            annual_twrr=analyzer.annual_twrr,
            daily_twrr=analyzer.daily_twrr,
            daily_mwrr=analyzer.daily_mwrr,
            gain=analyzer.gain,
            daily_gain=analyzer.daily_gain,
            monthly_gain=analyzer.monthly_gain,
            annual_gain=analyzer.annual_gain,
            value_of_receivables=analyzer.nav_calculator.value_of_receivables,
            value_of_stocks_minus_commission=analyzer.nav_calculator.value_of_stocks_minus_commission,
        )
        st = StatisticsExcelExporter([statistics_obj])

        op = OptionExcelExporter(
            value_of_stocks_minus_commission=analyzer.nav_calculator.value_of_stocks_minus_commission,
            aum_minus_commission=analyzer.nav_calculator.aum_minus_commission,
            total_nav_minus_commission=analyzer.nav_calculator.total_nav_minus_commission,
            queryset=option_analyzers,
        )

        ac = ActionExcelExporter(
            queryset=(
                BaseAction.objects.filter(portfolio=single_portfolio)
                .prefetch_related('balance_changes')
                .annotate(
                    balance_change=Coalesce(
                        Sum('balance_changes__change_amount'),
                        Value(0, output_field=FloatField()),
                    )
                )
            ).order_by('-datetime', '-created'),
        )

        pe = PerformanceExcelExporter(
            queryset=PortfolioStatistics.objects.filter(portfolio=single_portfolio)
        )

        re = ReceivableExcelExporter(
            queryset=Receivable.objects.filter(portfolio=single_portfolio),
        )

        full_export = PortfolioFullExcelExporter(
            statistics_exporter=st,
            option_exporter=op,
            action_exporter=ac,
            performance_exporter=pe,
            receivable_exporter=re,
        ).generate_excel()

        excel_file = BytesIO(full_export.getvalue())
        workbook = load_workbook(excel_file)

        expected_number_of_sheets = 5
        assert (
            len(workbook.sheetnames) == expected_number_of_sheets
        ), f'Expected {expected_number_of_sheets} sheets, but found {len(workbook.sheetnames)}'


@pytest.mark.django_db()
class TestPortfolioFullExcelExportAPI:
    def assert_excel_sheet_count(self, response, expected_sheet_count):
        """Assert the number of sheets in the Excel response."""
        workbook = load_workbook(filename=BytesIO(response.content))
        assert (
            len(workbook.sheetnames) == expected_sheet_count
        ), f'Expected {expected_sheet_count} sheets, but found {len(workbook.sheetnames)}'

    def assert_excel_row_number(self, response, sheet_name, expected_row_number):
        """Assert the number of rows in a specific sheet."""
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook[sheet_name]
        assert (
            sheet.max_row == expected_row_number
        ), f"Expected {expected_row_number} rows in sheet '{sheet_name}', but found {sheet.max_row}"

    def get_full_export_url(self, portfolio_uuid, target_date=None):
        url = reverse(
            'portfolios:full-excel-export',
            kwargs={'portfolio_uuid': portfolio_uuid},
        )
        if target_date:
            url += f'?target_date={target_date}'
        return url

    def save_response_to_tmp(
        self, response, filename='/tmp/portfolio_full_export.xlsx'
    ):
        os.makedirs(os.path.dirname(filename), exist_ok=True)
        with open(filename, 'wb') as f:
            f.write(response.content)
        return filename

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithDataExists_fullExportCalledWithoutTargetDate_correctResponseReturned(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
        receivables,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2025, 5, 19, 12, 0, 0, tzinfo=pytz.utc
        )
        portfolio = portfolio_with_a_lot_of_statistics_data
        url = self.get_full_export_url(portfolio.uuid)

        response = api_client_with_auth_header.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="portfolio-full-export-at-2025-05-19.xlsx"'
        )
        assert (
            response.get('Content-Type')
            == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )

        self.assert_excel_sheet_count(response, 5)

        self.assert_excel_row_number(response, 'Statistics', 2 + 1)
        self.assert_excel_row_number(response, 'Performances', 100 + 2)

    @pytest.mark.django_db()
    def test_unauthorizedUserExists_fullExportCalled_forbiddenReturned(
        self,
        random_ass_api_client,
        portfolio_with_a_lot_of_statistics_data,
    ):
        portfolio = portfolio_with_a_lot_of_statistics_data
        url = self.get_full_export_url(portfolio.uuid)

        response = random_ass_api_client.get(url)

        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_invalidPortfolioUUID_fullExportCalled_notFoundReturned(
        self,
        api_client_with_auth_header,
    ):
        invalid_uuid = 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'
        url = self.get_full_export_url(invalid_uuid)

        response = api_client_with_auth_header.get(url)

        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portoflioExists_FullExportAPICalledWithCustomTargetDate_correctResponseReturned(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
        receivables,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )
        portfolio = portfolio_with_a_lot_of_statistics_data
        target_date = '2023-10-01'
        url = self.get_full_export_url(portfolio.uuid, target_date=target_date)

        response = api_client_with_auth_header.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="portfolio-full-export-at-2023-10-01.xlsx"'
        )
        self.assert_excel_sheet_count(response, 5)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portoflioExists_fullExportWithoutTargetDateCalled_usesCurrentDate(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
        receivables,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            1990, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )
        portfolio = portfolio_with_a_lot_of_statistics_data
        url = self.get_full_export_url(portfolio.uuid)

        response = api_client_with_auth_header.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="portfolio-full-export-at-1990-11-01.xlsx"'
        )
        self.assert_excel_sheet_count(response, 5)
        self.assert_excel_row_number(response, 'Performances', 2 + 0)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_emptyPortfolioExists_fullExportCalled_correctStructureReturned(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2025, 5, 19, 12, 0, 0, tzinfo=pytz.utc
        )
        portfolio = single_portfolio
        url = self.get_full_export_url(portfolio.uuid)

        response = api_client_with_auth_header.get(url)

        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="portfolio-full-export-at-2025-05-19.xlsx"'
        )
        self.assert_excel_sheet_count(response, 5)

        self.assert_excel_row_number(response, 'Statistics', 2 + 1)
        self.assert_excel_row_number(response, 'Options', 2 + 0)
        self.assert_excel_row_number(response, 'Performances', 2 + 0)
        self.assert_excel_row_number(response, 'Actions', 2 + 0)
        self.assert_excel_row_number(response, 'Receivables', 2 + 0)
