from datetime import datetime
from io import BytesIO
from unittest import mock

import pytest
from openpyxl.reader.excel import load_workbook
from rest_framework import status
from rest_framework.reverse import reverse


@mock.patch(
    'securities.price_v2.Price.get_price_of_security_for_a_date',
    new=lambda self, x, y: 2000,
)
class TestSecurityExcelExporterAPI:
    def assert_excel_row_number(self, response, expected_row_number):
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook.active
        assert sheet.max_row == expected_row_number

    @pytest.mark.django_db()
    def test_portfolioWithSecuritiesExists_securityExportAPICalled_correctResponseReturned(
        self, api_client_with_auth_header, portfolio_with_owned_securities
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-excel-export',
                kwargs={'portfolio_uuid': portfolio_with_owned_securities.uuid},
            )
            + f'?target_date={datetime(2025, 5, 7).date()}'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Stock-Portfolio-Report-at-1404-02-17.xlsx"'
        )
        # 1 row for totals
        # 2 rows for headers
        # 3 rows of data
        self.assert_excel_row_number(response, 3 + 2 + 1 + 4)

    @pytest.mark.django_db()
    def test_userNotOwnerOfPortfolio_SecurityExportAPICalled_errorReturned(
        self,
        snapshot,
        random_ass_api_client,
        portfolio_with_owned_securities,
    ):
        response = random_ass_api_client.get(
            reverse(
                'portfolios:securities:security-excel-export',
                kwargs={'portfolio_uuid': portfolio_with_owned_securities.uuid},
            )
            + f'?target_date={datetime(2025, 5, 7).date()}'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_portfolioExists_securityExportAPICalledWithWrongUUID_errorReturned(
        self,
        snapshot,
        api_client_with_auth_header,
        portfolio_with_owned_securities,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-excel-export',
                kwargs={'portfolio_uuid': 'f9a81ad9-3a66-4a30-879d-d2aaa58bd4ff'},
            )
            + f'?target_date={datetime(2025, 5, 7).date()}'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)
