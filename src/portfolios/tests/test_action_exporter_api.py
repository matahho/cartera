import datetime
from io import BytesIO
from unittest import mock
import pytest
import pytz
from openpyxl.reader.excel import load_workbook
from rest_framework import status
from rest_framework.reverse import reverse


class TestActionExcelExporterAPI:
    def assert_excel_row_number(self, response, expected_row_number):
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook.active
        assert sheet.max_row == expected_row_number

    @pytest.mark.django_db()
    def test_portfolioWithActionssExists_actionExportAPICalled_correctResponseReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?start_date={datetime.date(1990, 10, 10)}&end_date={datetime.date(2030, 12, 10)}'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Portfolio-actions-export-from-(1401-10-11)-to-(1402-07-19).xlsx"'
        )
        self.assert_excel_row_number(response, len(all_actions) + 2 + 2)

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_actionExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        single_portfolio,
        portfolio_with_change_data,
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?start_date={datetime.date(1990, 10, 10)}&end_date={datetime.date(2030, 12, 10)}'
        )
        assert response.status_code == status.HTTP_403_FORBIDDEN
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_actionExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + f'?start_date={datetime.date(1990, 10, 10)}&end_date={datetime.date(2030, 12, 10)}'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioWithSomeActionsExists_exportAPICalledWithActionTypeFilter_filtersAppliedCorrectly(
        self,
        single_portfolio,
        api_client_with_auth_header,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=1990-10-10&max_date=2030-12-10&action_type=buy'
        )
        assert response.status_code == status.HTTP_200_OK
        self.assert_excel_row_number(response, 1 + 2)

    @pytest.mark.django_db()
    def test_portfolioWithSomeActions_exportAPICalledWithSecurityTypeFilter_filtersAppliedCorrectly(
        self,
        receivables,
        single_portfolio,
        api_client_with_auth_header,
        all_actions,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=1990-10-10&max_date=2030-12-10&security_type=stock'
        )

        self.assert_excel_row_number(response, 24 + 2)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_portfolioWithActionsExists_actionExportAPICalledWithoutSpecifingDate_responseReturnedSinceFirstObj(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
        all_actions,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 10, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Portfolio-actions-export-from-(1401-10-11)-to-(1402-07-19).xlsx"'
        )
        self.assert_excel_row_number(response, 20 + 2)

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_actionsExists_actionExportAPICalledWithoutSpecifingEndDate_ReturnedUntilToday(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?min_date=2010-1-1'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Portfolio-actions-export-from-(1401-08-10)-to-(1402-08-10).xlsx"'
        )

    @pytest.mark.django_db()
    @mock.patch('django.utils.timezone.now')
    def test_actionsExists_actionExportAPICalledWithoutSpecifingStartDate_ReturnedSinceFirstObjectSinceToday(
        self,
        mocked_timezone,
        api_client_with_auth_header,
        single_portfolio,
    ):
        mocked_timezone.return_value = datetime.datetime(
            2023, 11, 1, 12, 0, 0, tzinfo=pytz.utc
        )

        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:actions-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + '?max_date=2010-1-1'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Portfolio-actions-export-from-(1401-08-10)-to-(1402-08-10).xlsx"'
        )
