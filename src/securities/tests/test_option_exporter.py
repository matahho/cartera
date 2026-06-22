from django.utils import timezone
import pytest
from django.db.models import Q

from securities.api.v1.serializers.option_analyzer import (
    OptionSecurityPerformanceSerializer,
)
from securities.exporters.option_excel_exporter import OptionExcelExporter
from portfolios.portfolio_analyzer import PortfolioPerformanceAnalyzer
from securities.analyzer.concrete_analyzers import PortfolioSecurityAnalyzer
from securities.models import SecurityChange
from securities.models.security import SecurityTypeChoices
import datetime
from io import BytesIO
from unittest import mock
import pytz
from openpyxl.reader.excel import load_workbook
from rest_framework import status
from rest_framework.reverse import reverse


class TestOptionExcelExporter:
    @pytest.mark.django_db()
    def test_portfolioWithOptionsExists_tryToExportThemIntoExcel_exportedCorrectly(
        self, single_portfolio, all_actions, snapshot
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

        serializer = OptionSecurityPerformanceSerializer(
            [analyzer.security_performance for analyzer in option_analyzers], many=True
        )
        portfolio_analyzer = PortfolioPerformanceAnalyzer(
            single_portfolio, target_date=target_date
        )
        portfolio_analyzer.calculate_all()

        exporter = OptionExcelExporter(
            value_of_stocks_minus_commission=portfolio_analyzer.nav_components.value_of_stocks_minus_commission,
            aum_minus_commission=portfolio_analyzer.nav_components.aum_minus_commission,
            total_nav_minus_commission=portfolio_analyzer.nav_components.total_nav_minus_commission,
            serialized_data=serializer.data,
            title='',
        )

        formatted_data = exporter.get_formatted_data()
        snapshot.assert_match(formatted_data)

    @pytest.mark.django_db()
    def test_portfolioWithoutAnyOptionsExists_tryToExportThemIntoExcel_emptyExcelEportedCorrectly(
        self, single_portfolio, snapshot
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

        serializer = OptionSecurityPerformanceSerializer(
            [analyzer.security_performance for analyzer in option_analyzers], many=True
        )
        portfolio_analyzer = PortfolioPerformanceAnalyzer(
            single_portfolio, target_date=target_date
        )
        portfolio_analyzer.calculate_all()
        exporter = OptionExcelExporter(
            value_of_stocks_minus_commission=portfolio_analyzer.nav_components.value_of_stocks_minus_commission,
            aum_minus_commission=portfolio_analyzer.nav_components.aum_minus_commission,
            total_nav_minus_commission=portfolio_analyzer.nav_components.total_nav_minus_commission,
            serialized_data=serializer.data,
            title='',
        )

        assert exporter.get_formatted_data() == []


class TestOptionExcelExporterAPI:
    def assert_excel_row_number(self, response, expected_row_number):
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook.active
        assert sheet.max_row == expected_row_number

    @pytest.mark.django_db()
    def test_portfolioWithOptionsExists_optionExportAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?target_date=2030-12-10'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Option-Report-at-1409-09-19.xlsx"'
        )
        self.assert_excel_row_number(response, 1 + 2 + 1 + 4)

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_optionExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        single_portfolio,
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:securities:options-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?target_date=2030-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_optionExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-excel-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + '?target_date=2030-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithOptionssExists_optionExportAPICalledWithoutSpecifingTargetDate_responseReturnedUntillNow(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:options-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Option-Report-at-1402-08-10.xlsx"'
        )

        self.assert_excel_row_number(response, 1 + 2 + 1 + 4)
