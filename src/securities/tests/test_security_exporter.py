import datetime
from io import BytesIO
from unittest import mock

import jdatetime
import pytest
from django.conf import settings
from django.test import override_settings
from django.utils import timezone
from django.utils.timezone import make_naive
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
            + f'?target_date={datetime.date(2025, 5, 7)}'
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
            + f'?target_date={datetime.date(2025, 5, 7)}'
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
            + f'?target_date={datetime.date(2025, 5, 7)}'
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    @override_settings(TIME_ZONE='Asia/Tehran')
    def test_portfolioExists_securityExportrCalled_appendTimestampCorrectly(
        self, api_client_with_auth_header, single_portfolio
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:securities:security-excel-export',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
            + f'?target_date={datetime.date(2025, 5, 7)}'
        )
        assert response.status_code == status.HTTP_200_OK
        workbook = load_workbook(filename=BytesIO(response.content))
        sheet = workbook.active

        timestamp_str = sheet.cell(sheet.max_row, 2).value

        jalali_datetime = jdatetime.datetime.strptime(
            timestamp_str, settings.EXPORT_WATERMARK_DATETIME_FORMAT
        )
        gregorian_datetime = jalali_datetime.togregorian()

        diff = abs(make_naive(timezone.now()) - gregorian_datetime)
        assert diff <= datetime.timedelta(minutes=1)
