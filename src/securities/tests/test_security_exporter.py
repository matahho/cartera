from unittest import mock
import pytest
from datetime import datetime
from io import BytesIO
from openpyxl.reader.excel import load_workbook
from rest_framework import status
from rest_framework.reverse import reverse
from actions.buys.models import Buy
from actions.capital_raise.models import CapitalRaise
from actions.sales.models import Sale
from actions.security_deposits.models import SecurityDeposit


@pytest.fixture(autouse=True)
def mocked_security_change_on_commit():
    with mock.patch(
        'securities.models.security_change.transaction.on_commit', new=lambda fn: fn()
    ) as _fixture:
        yield _fixture


@pytest.fixture()
def portfolio_with_owned_securities(securities, single_portfolio):
    SecurityDeposit.objects.create_manual(
        portfolio=single_portfolio,
        deposit_volume=2000,
        deposit_price=2000,
        total_paid_amount=2000 * 2000,
        issuance_nav_per_unit=100,
        security=securities[0],
        datetime=datetime(2025, 5, 4),
    )
    CapitalRaise.objects.create_manual(
        security=securities[0],
        portfolio=single_portfolio,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=datetime(2025, 5, 5),
        owned_shares_count_before_raise=2000,
    )
    Sale.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=900,
        total_value=2000 * 900,
        security=securities[0],
        datetime=datetime(2025, 5, 6),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[0],
        datetime=datetime(2025, 5, 7),
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[1],
        datetime=datetime(2025, 5, 4),
    )
    CapitalRaise.objects.create_manual(
        security=securities[1],
        portfolio=single_portfolio,
        capital_before_raise=10_000_000_000,
        market_cap_before_raise=10_000_000_000,
        accumulated_profit_amount=10_000_000_000,
        datetime=datetime(2025, 5, 5),
        owned_shares_count_before_raise=2000,
    )
    Buy.objects.create_manual(
        portfolio=single_portfolio,
        volume=2000,
        inoperative_price=2000,
        total_value=2000 * 2000,
        security=securities[2],
        datetime=datetime(2025, 5, 4),
    )
    return single_portfolio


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
        self.assert_excel_row_number(response, 3 + 2 + 1)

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
