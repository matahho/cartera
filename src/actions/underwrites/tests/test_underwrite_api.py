from datetime import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse
from actions.underwrites.models import Underwrite


class TestUnderwriteAPI:
    @pytest.mark.django_db()
    def test_noUnderwriteExists_userTryToCreateNewOne_newActionCreatedCorrectly(
        self,
        api_client_with_auth_header,
        underwrite_security,
        single_portfolio,
        determined_security,
    ):
        before_create_counter = Underwrite.objects.count()
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:underwrite:underwrite-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2003, 2, 14, 1, 1, 1)),
                security_id=underwrite_security.enigma_id,
                underlying_asset_id=determined_security.enigma_id,
                inoperative_price=10_000,
                volume=1000,
                total_value=10_000_000,
            ),
        )
        after_create_counter = Underwrite.objects.count()
        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_counter == before_create_counter + 1

    @pytest.mark.django_db()
    def test_underwriteExists_tryToUpdateIt_updatedCorrectly(
        self,
        api_client_with_auth_header,
        underwrite,
        underwrite_security,
        single_portfolio,
        snapshot,
        fund_security,
    ):
        before_update_counter = Underwrite.objects.count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:underwrite:underwrite-detail',
                kwargs={
                    'uuid': underwrite.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
            ),
        )
        after_update_counter = Underwrite.objects.all().count()
        assert response.status_code == status.HTTP_200_OK
        assert after_update_counter - before_update_counter == 0
        assert Underwrite.objects.first().total_value == 999_999
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_underwriteExists_tryToDeleteUnderwrite_deletedCorrectly(
        self,
        underwrite,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        before_delete_counter = Underwrite.objects.count()

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:underwrite:underwrite-detail',
                kwargs={
                    'uuid': underwrite.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )

        after_delete_counter = Underwrite.objects.count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_counter == before_delete_counter - 1

    @pytest.mark.django_db()
    def test_noUnderwriteExists_tryToCreateOneWithInvalidUnderlyingAssetOrSecurity_Error400(
        self,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
        underwrite_security,
        determined_security,
    ):
        before_create_counter = Underwrite.objects.count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:underwrite:underwrite-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2003, 2, 14, 1, 1, 1)),
                security_id=underwrite_security.enigma_id,
                underlying_asset_id='invalid_id',
                inoperative_price=10_000,
                volume=1000,
                total_value=10_000_000,
            ),
        )

        after_create_counter = Underwrite.objects.count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert after_create_counter == before_create_counter

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:underwrite:underwrite-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2003, 2, 14, 1, 1, 1)),
                security_id='invalid_enigma_id',
                underlying_asset_id=determined_security.enigma_id,
                inoperative_price=10_000,
                volume=1000,
                total_value=10_000_000,
            ),
        )

        after_create_counter = Underwrite.objects.count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert after_create_counter == before_create_counter

    @pytest.mark.django_db()
    def test_noUnderwriteExists_tryToCreateNewOneButManagerNotOwnerOfPortfolio_permissionErrorRaised(
        self,
        snapshot,
        portfolio_with_security_change_data,
        fund_security,
        random_ass_api_client,
        determined_security,
        underwrite_security,
    ):
        response = random_ass_api_client.post(
            reverse(
                'portfolios:underwrite:underwrite-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_security_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2003, 2, 14, 1, 1, 1)),
                security_id=underwrite_security.enigma_id,
                underlying_asset_id=determined_security.enigma_id,
                inoperative_price=10_000,
                volume=1000,
                total_value=10_000_000,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_underwriteExists_tryToUpdateItsSecurity_securityCannotBeUpdated(
        self,
        api_client_with_auth_header,
        underwrite,
        underwrite_security,
        single_portfolio,
        snapshot,
        fund_security,
        determined_security,
    ):
        before_update_counter = Underwrite.objects.count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:underwrite:underwrite-detail',
                kwargs={
                    'uuid': underwrite.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                underlying_asset_id=fund_security.enigma_id,
            ),
        )
        after_update_counter = Underwrite.objects.all().count()
        assert response.status_code == status.HTTP_200_OK
        assert Underwrite.objects.first().underlying_asset == determined_security
        assert after_update_counter - before_update_counter == 0
        assert Underwrite.objects.first().total_value == 999_999
        snapshot.assert_match(response.content)
