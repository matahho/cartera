import pytest
from django.urls import reverse
from rest_framework import status


@pytest.mark.django_db()
class TestPortfolioFullExcelExportAPI:
    @pytest.mark.django_db()
    def test_portfolioWithDataExists_fullExcelExportCalledWithoutTargetDate_correctResponseReturned(
        self,
        api_client_with_auth_header,
        portfolio_with_a_lot_of_statistics_data,
        receivables,
        all_actions,
    ):
        portfolio = portfolio_with_a_lot_of_statistics_data
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:full-export-excel-export',
                kwargs={'portfolio_uuid': portfolio.uuid},
            )
            + '?target_date=2025-05-19'
        )
        assert response.status_code == status.HTTP_200_OK
        assert (
            response.get('Content-Disposition')
            == 'attachment; filename="Full-Export-at-2025-05-19.xlsx"'
        )
        assert (
            response.get('Content-Type')
            == 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
        )
