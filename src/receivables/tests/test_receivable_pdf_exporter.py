import datetime
from unittest import mock

import pytest
import pytz
from rest_framework import status
from rest_framework.reverse import reverse
from actions.checkouts.models import CheckoutAndDeposit
from actions.stock_right_dismissals.models import StockRightDismissal
from receivables.exporters.receivable_pdf_exporter import ReceivablePDFExporter
from receivables.models import Receivable, ReceivableTypeChoice
from receivables.api.v1.serializers import ReceivableSerializer


@pytest.mark.skip()
class TestReceivablePDFExporter:
    @pytest.mark.django_db()
    def test_portfolioWithSomeReceivables_tryToExportThemIntoPDF_exportedCorrectly(
        self, receivables, single_portfolio, snapshot
    ):
        filtered_qs = Receivable.objects.filter(portfolio=single_portfolio)
        serializer = ReceivableSerializer(filtered_qs, many=True)
        exporter = ReceivablePDFExporter(serialized_data=serializer.data, title='')

        exporter.generate_pdf()

        for i, item in enumerate(exporter.serialized_data):
            item.pop('id')
        snapshot.assert_match(list(exporter.serialized_data))

    @pytest.mark.django_db()
    def test_portfolioWithoutSomeRecievables_tryToExportThemIntoPDF_EmptyPDFExportedCorrectly(
        self, single_portfolio, portfolios, dummy_action, determined_security
    ):
        Receivable.objects.create(
            portfolio=portfolios[0],
            causal_action=dummy_action,
            datetime=datetime.date(2020, 1, 1),
            security=determined_security,
            type=ReceivableTypeChoice.dismissed_stock_right,
        )

        filtered_qs = Receivable.objects.filter(portfolio=single_portfolio)
        serializer = ReceivableSerializer(filtered_qs, many=True)

        exporter = ReceivablePDFExporter(serialized_data=serializer.data, title='')
        assert exporter.serialized_data == []


@pytest.mark.skip()
class TestReceivablePDFExporterAPI:
    @pytest.mark.django_db()
    def test_portfolioWithReceivablesExists_receivablePDFExportAPICalled_correctResponseReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        receivables,
        live_server,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=1990-10-10&max_date=2030-12-10'
        )

        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Report-from-1369-07-18-to-1409-09-19.pdf"'
        )

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_recievablePDFExportAPICalled_errorReturned(
        self, snapshot, random_ass_api_client, single_portfolio
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2024-10-10&max_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_portfolioExists_recievablePDFExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + '?min_date=2024-10-10&max_date=2024-12-10'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_portfolioWithSomeReceivables_recievablePDFExportAPICalledWithSecurityIDFilter_filtersAppliedCorrectly(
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
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?min_date=1990-01-01&max_date=2025-01-01&security_id={securities[0].enigma_id}'
        )
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    def test_portfolioWithSomeReceivables_recievablePDFExportAPICalledWithIsCheckedOutFilter_filtersAppliedCorrectly(
        self, receivables, single_portfolio, snapshot, api_client_with_auth_header
    ):
        CheckoutAndDeposit.objects.create_manual(
            portfolio=single_portfolio,
            datetime=datetime.datetime(2023, 10, 10, 12, 0, 0),
            receivable=receivables[0],
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2020-01-01&max_date=2025-01-01&not_checked_out=0'
        )
        assert response.status_code == status.HTTP_200_OK

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_receivablesExist_receivablePDFExportAPICalledWithoutSpecifingEndDate_ReturnedForLastYearSinceStartDate(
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
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2010-01-01'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Report-from-1388-10-11-to-1402-08-10.pdf"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_receivablesExist_receivablePDFExportAPICalledWithoutSpecifyingStartDate_ReturnedForLastYearSinceEndDate(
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
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?max_date=2010-01-01'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Report-to-1388-10-11.pdf"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_receivablesExist_receivablePDFExportAPICalledWithTimeZoneDateFormat_ReturnedForLastYearSinceEndDate(
        self,
        mocked_timezone,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        receivables,
    ):
        tehran_tz = pytz.timezone('Asia/Tehran')
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=tehran_tz
        )
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:receivables:receivables-pdf-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?max_date=2010-01-01'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Receivable-Report-to-1388-10-11.pdf"'
        )
