import datetime
from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.stock_right_usages.models import StockRightUsage
from balance.models import BalanceChange
from securities.exceptions import OriginalSecurityDoesNotExistsError
from securities.models import SecurityChange, Security
from securities.utils import get_original_security_of_a_stock_right


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
class TestStockRightUsageAPI:
    stock_right_usage_list_url_name = (
        'portfolios:stock-right-usages:stock-right-usages-list'
    )
    stock_right_usage_detail_url_name = (
        'portfolios:stock-right-usages:stock-right-usages-detail'
    )

    @pytest.mark.django_db()
    def test_stockRightExists_createUsageAPICalled_usageCreated(
        self,
        stock_right_security_with_original_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.stock_right_usage_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'stock_right_security_id': stock_right_security_with_original_security.enigma_id,
                'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                'used_volume': 1000,
            },
        )
        added_security = SecurityChange.objects.get(
            portfolio=single_portfolio,
            security=get_original_security_of_a_stock_right(
                stock_right_security_with_original_security
            ),
        )
        deducted_security = SecurityChange.objects.get(
            portfolio=single_portfolio,
            security=stock_right_security_with_original_security,
        )
        balance_change = BalanceChange.objects.get(portfolio=single_portfolio)
        assert added_security.volume_change == 1000
        assert deducted_security.volume_change == -1000
        assert balance_change.change_amount == -1000 * Security.SECURITY_NOMINAL_PRICE
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightExistsButOriginalSecurityDoesNotExists_createUsageAPICalled_serverErrorReturned(
        self,
        stock_right_security_without_original_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        with pytest.raises(OriginalSecurityDoesNotExistsError):
            api_client_with_auth_header.post(
                reverse(
                    self.stock_right_usage_list_url_name,
                    kwargs={'portfolio_uuid': single_portfolio.uuid},
                ),
                data={
                    'stock_right_security_id': stock_right_security_without_original_security.enigma_id,
                    'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                    'used_volume': 1000,
                },
            )

    @pytest.mark.django_db()
    def test_securityIsNotStockRight_createUsageAPICalled_badRequestErrorReturned(
        self,
        determined_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.stock_right_usage_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'stock_right_security_id': determined_security.enigma_id,
                'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                'used_volume': 1000,
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightUsageExists_deleteUsageAPICalled_deletedSuccessfully(
        self, stock_right_usage, api_client_with_auth_header, single_portfolio, snapshot
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                self.stock_right_usage_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(stock_right_usage.uuid),
                },
            ),
        )
        assert not StockRightUsage.objects.exists()
        assert not BalanceChange.objects.exists()
        assert not SecurityChange.objects.exists()
        assert response.status_code == status.HTTP_204_NO_CONTENT
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightUsageExists_editUsageAPICalled_deletedSuccessfully(
        self, stock_right_usage, api_client_with_auth_header, single_portfolio, snapshot
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                self.stock_right_usage_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(stock_right_usage.uuid),
                },
            ),
            data={'used_volume': 2000},
        )
        assert (
            BalanceChange.objects.first().change_amount
            == 2000 * Security.SECURITY_NOMINAL_PRICE * -1
        )
        stock_right_change = SecurityChange.objects.get(
            portfolio=single_portfolio, security=stock_right_usage.stock_right_security
        )
        original_security_change = SecurityChange.objects.get(
            portfolio=single_portfolio, security=stock_right_usage.original_security
        )
        assert stock_right_change.volume_change == -2000
        assert original_security_change.volume_change == 2000
        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightUsageExists_editUsageAPICalledAndStockRightIdProvided_noErrorRaised(
        self, stock_right_usage, api_client_with_auth_header, single_portfolio, snapshot
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                self.stock_right_usage_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(stock_right_usage.uuid),
                },
            ),
            data={'used_volume': 9091, 'stock_right_security_id': 'sadadsdaada'},
        )

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightDoesNotExists_createUsageAPICalled_badRequestReturned(
        self,
        stock_right_security_with_original_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.stock_right_usage_list_url_name,
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data={
                'stock_right_security_id': 'wrong-security-id',
                'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                'used_volume': 1000,
            },
        )
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        snapshot.assert_match(response.content)
