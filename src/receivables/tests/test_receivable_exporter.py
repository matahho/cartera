import datetime
from io import BytesIO
from unittest import mock

import pytest
import pytz
from openpyxl.reader.excel import load_workbook
from rest_framework import status
from rest_framework.reverse import reverse
from actions.checkouts.models import CheckoutAndDeposit
from actions.stock_right_dismissals.models import StockRightDismissal
from receivables.receivable_exporter import ReceivableExcelExporter
from receivables.models import Receivable, ReceivableTypeChoice


class TestReceivableExcelExporter:
    @pytest.mark.django_db()
    def test_portfolioWithSomeReceivables_tryToExportThemIntoExcel_exportedCorrectly(
        self, receivables, single_portfolio, snapshot
    ):
        exporter = ReceivableExcelExporter(
            queryset=Receivable.objects.filter(portfolio=single_portfolio),
            start_date=datetime.date(2020, 1, 1),
            end_date=datetime.date(2025, 1, 1),
        )
        exporter.generate_excel()

        data = exporter.get_data()
        for i, item in enumerate(data):
            item.pop('id')
        snapshot.assert_match(list(data))

    @pytest.mark.django_db()
    def test_portfolioWithoutSomeRecievables_tryToExportThemIntoExcel_EmptyExcelExportedCorrectly(
        self, single_portfolio, portfolios, dummy_action, determined_security
    ):
        Receivable.objects.create(
            portfolio=portfolios[0],
            causal_action=dummy_action,
            datetime=datetime.date(2020, 1, 1),
            security=determined_security,
            type=ReceivableTypeChoice.dismissed_stock_right,
        )

        exporter = ReceivableExcelExporter(
            queryset=Receivable.objects.filter(portfolio=single_portfolio),
            start_date=datetime.date(2020, 1, 1),
            end_date=datetime.date(2025, 1, 1),
        )

        assert exporter.get_data() == []


class TestReceivableExcelExporterAPI:
    def assert_excel_row_number(self, response, expected_row_number):
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook.active
        assert sheet.max_row == expected_row_number

    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receiableExportAPICalled_correctResponseReturned(
        self, snapshot, api_client_with_auth_header, single_portfolio, receivables
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=1990-10-10&max_date=2030-12-10'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Export-from(1369-07-18)-to(1409-09-19).xlsx"'
        )
        self.assert_excel_row_number(response, 10 + 2)

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_RecievableExportAPICalled_errorReturned(
        self, snapshot, random_ass_api_client, single_portfolio
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2024-10-10&max_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_exportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + '?min_date=2024-10-10&max_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithSomeReceivables_exportAPICalledWithSecurityIDFilter_filtersAppliedCorrectly(
        self,
        receivables,
        single_portfolio,
        snapshot,
        securities,
        api_client_with_auth_header,
    ):
        StockRightDismissal.objects.create_manual(
            portfolio=single_portfolio,
            stock_right_security=securities[0],
            dismissed_volume=100,
            total_receivable_amount=10000,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?min_date=1990-1-1&max_date=2025-1-1&security_id={securities[0].enigma_id}'
        )
        assert response.status_code == status.HTTP_200_OK
        self.assert_excel_row_number(response, 1 + 2)

    @pytest.mark.django_db()
    def test_portfolioWithSomeReceivables_exportAPICalledWithIsCheckedOutFilter_filtersAppliedCorrectly(
        self, receivables, single_portfolio, snapshot, api_client_with_auth_header
    ):
        CheckoutAndDeposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            receivable=receivables[0],
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2020-1-1&max_date=2025-1-1&not_checked_out=0'
        )

        self.assert_excel_row_number(response, 1 + 2)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithReceivablesExists_receiableExportAPICalledWithoutSpecifingDate_responseReturnedForLastYear(
        self,
        mocked_timezone,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        receivables,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Export-from(1402-08-10)-to(1403-08-10).xlsx"'
        )
        self.assert_excel_row_number(response, 10 + 2)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_receivablesExists_receiableExportAPICalledWithoutSpecifingEndDate_ReturnedForLastYearSinceStartDate(
        self,
        mocked_timezone,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        receivables,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2010-1-1'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Export-from(1388-10-11)-to(1389-10-11).xlsx"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_receivablesExists_receiableExportAPICalledWithoutSpecifingStartDate_ReturnedForLastYearSinceEndDate(
        self,
        mocked_timezone,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        receivables,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?max_date=2010-1-1'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Export-from(1387-10-12)-to(1388-10-11).xlsx"'
        )
