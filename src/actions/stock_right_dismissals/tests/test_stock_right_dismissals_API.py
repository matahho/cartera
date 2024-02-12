import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.stock_right_dismissals.models import StockRightDismissal
from receivables.models import ReceivableChange, Receivable, ReceivableTypeChoice
from securities.models import SecurityChange


class TestStockRightDismissalsAPI:
    stock_right_dismissals_list_url_name = (
        'portfolios:stock-right-dismissals:stock-right-dismissals-list'
    )
    stock_right_dismissals_detail_url_name = (
        'portfolios:stock-right-dismissals:stock-right-dismissals-detail'
    )

    @pytest.mark.django_db()
    def test_stockRightExists_createDismissalsAPICalled_dismissalCreated(
        self,
        stock_right_security_with_original_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.stock_right_dismissals_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'stock_right_security_id': stock_right_security_with_original_security.enigma_id,
                'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                'dismissed_volume': 1000,
                'receivable_amount_per_share': 2000,
            },
        )
        deducted_security = SecurityChange.objects.get(
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
        )
        receivable_change = ReceivableChange.objects.get(portfolio=single_portfolio)
        receivable = Receivable.objects.get(portfolio=single_portfolio)
        assert deducted_security.volume_change == -1000
        assert receivable_change.total_value_change == 1000 * 2000
        assert receivable.amount == 2000 * 1000
        assert receivable.type == ReceivableTypeChoice.dismissed_stock_right
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_securityIsNotStockRight_createDismissalAPICalled_badRequestErrorReturned(
        self,
        determined_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.stock_right_dismissals_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'stock_right_security_id': determined_security.enigma_id,
                'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                'dismissed_volume': 1000,
                'receivable_amount_per_share': 2000,
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightDismissalExists_deleteDismissalAPICalled_deletedSuccessfully(
        self,
        stock_right_dismissal,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                self.stock_right_dismissals_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(stock_right_dismissal.uuid),
                },
            ),
        )
        assert not StockRightDismissal.objects.exists()
        assert not ReceivableChange.objects.exists()
        assert not Receivable.objects.exists()
        assert not SecurityChange.objects.exists()
        assert response.status_code == status.HTTP_204_NO_CONTENT
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightDismissalExists_editDismissalAPICalled_deletedSuccessfully(
        self,
        stock_right_dismissal,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                self.stock_right_dismissals_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(stock_right_dismissal.uuid),
                },
            ),
            data={'dismissed_volume': 2000, 'receivable_amount_per_share': 3000},
        )
        receivable = Receivable.objects.first()
        assert ReceivableChange.objects.first().total_value_change == 2000 * 3000
        stock_right_change = SecurityChange.objects.get(
            portfolio=single_portfolio,
            security=stock_right_dismissal.stock_right_security,
        )
        assert stock_right_change.volume_change == -2000
        assert response.status_code == status.HTTP_200_OK
        assert receivable.amount == 2000 * 3000
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightDismissalExists_editDismissalAPICalledWithNewSecurityID_editedSuccessfullyAndSecurityIgnored(
        self,
        stock_right_dismissal,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                self.stock_right_dismissals_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(stock_right_dismissal.uuid),
                },
            ),
            data={
                'dismissed_volume': 2000,
                'receivable_amount_per_share': 3000,
                'stock_right_security_id': 'asdasdad',
            },
        )
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightDoesNotExists_createDismissalAPICalled_badRequestReturned(
        self,
        stock_right_security_with_original_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.stock_right_dismissals_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'stock_right_security_id': 'wrong-security-id',
                'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                'dismissed_volume': 1000,
                'receivable_amount_per_share': 3000,
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
