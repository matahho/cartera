import datetime
from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.denied_stock_right_usages.models import DeniedStockRightUsage
from securities.exceptions import OriginalSecurityDoesNotExistsError
from securities.models import SecurityChange
from securities.utils import get_original_security_of_a_stock_right


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
class TestDeniedStockRightUsagesAPI:
    denied_stock_right_usages_list_url_name = (
        'portfolios:denied-stock-right-usages:denied-stock-right-usages-list'
    )
    denied_stock_right_usages_detail_url_name = (
        'portfolios:denied-stock-right-usages:denied-stock-right-usages-detail'
    )

    @pytest.mark.django_db()
    def test_stockRightExists_createDeniedAPICalled_deniedStockRighUsagesCreated(
        self,
        stock_right_security_with_original_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.denied_stock_right_usages_list_url_name,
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

        assert added_security.volume_change == 1000
        assert deducted_security.volume_change == -1000
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightExistsButOriginalSecurityDoesNotExists_createDeniedStockRightUsagesAPICalled_serverErrorReturned(
        self,
        stock_right_security_without_original_security,
        api_client_with_auth_header,
        single_portfolio,
    ):
        with pytest.raises(OriginalSecurityDoesNotExistsError):
            api_client_with_auth_header.post(
                reverse(
                    self.denied_stock_right_usages_list_url_name,
                    kwargs={'portfolio_uuid': single_portfolio.uuid},
                ),
                data={
                    'stock_right_security_id': stock_right_security_without_original_security.enigma_id,
                    'datetime': datetime.datetime(2023, 10, 10, 12, 0, 0),
                    'used_volume': 1000,
                },
            )

    @pytest.mark.django_db()
    def test_securityIsNotStockRight_createDeniedStockRightUsagesAPICalled_badRequestErrorReturned(
        self,
        determined_security,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.denied_stock_right_usages_list_url_name,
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
    def test_deniedStockRightUsagesExists_deniedStockRightUsagesDeleteAPICalled_deletedSuccessfully(
        self,
        denied_stock_right_usages,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                self.denied_stock_right_usages_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(denied_stock_right_usages.uuid),
                },
            ),
        )
        assert not DeniedStockRightUsage.objects.exists()
        assert not SecurityChange.objects.exists()
        assert response.status_code == status.HTTP_204_NO_CONTENT
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_deniedStockRightUsagesExists_editDeniedStockRightUsagesAPICalled_editedSuccessfully(
        self,
        denied_stock_right_usages,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                self.denied_stock_right_usages_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(denied_stock_right_usages.uuid),
                },
            ),
            data={'used_volume': 2000},
        )
        stock_right_change = SecurityChange.objects.get(
            portfolio=single_portfolio,
            security=denied_stock_right_usages.stock_right_security,
        )
        original_security_change = SecurityChange.objects.get(
            portfolio=single_portfolio,
            security=denied_stock_right_usages.original_security,
        )
        assert stock_right_change.volume_change == -2000
        assert original_security_change.volume_change == 2000
        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_deniedStockRightUsagesExists_editDeniedStockRightUsagesAPICalledAndStockRightIdProvided_noErrorRaised(
        self,
        denied_stock_right_usages,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                self.denied_stock_right_usages_detail_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                    'uuid': str(denied_stock_right_usages.uuid),
                },
            ),
            data={'used_volume': 9091, 'stock_right_security_id': 'sadadsdaada'},
        )

        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_stockRightDoesNotExists_createDeniedStockRightUsagesAPICalled_badRequestReturned(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.denied_stock_right_usages_list_url_name,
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
