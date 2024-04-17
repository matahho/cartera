from datetime import datetime

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from actions.withdrawals.models import Withdrawal


class TestWithdrawalActionAPI:
    @pytest.mark.django_db()
    def test_createWithdrawal_checkIfCreated_allOK(
        self,
        api_client_with_auth_header,
        portfolio_with_change_data,
    ):
        before_create_count = Withdrawal.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:withdrawal:withdrawal-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                redemption_nav_per_unit=100,
                redeemed_units=200,
            ),
        )

        after_create_count = Withdrawal.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1

    @pytest.mark.django_db()
    def test_updateWithdrawal_checkIfUpdated_allOK(
        self,
        withdrawal,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_count = Withdrawal.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:withdrawal:withdrawal-detail',
                kwargs={
                    'uuid': withdrawal.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                redemption_nav_per_unit=100,
                redeemed_units=200,
            ),
        )

        after_update_count = Withdrawal.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0

    @pytest.mark.django_db()
    def test_deleteWithdrawal_checkIfDeleted_allOK(
        self,
        withdrawal,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_count = Withdrawal.objects.all().count()
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:withdrawal:withdrawal-detail',
                kwargs={
                    'uuid': withdrawal.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_count = Withdrawal.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1

    @pytest.mark.django_db()
    def test_createWithdrawal_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data
    ):
        new_user = baker.make('accounts.User')
        api_client = APIClient()
        api_client.force_authenticate(user=new_user)
        statistics_url = reverse(
            'portfolios:withdrawal:withdrawal-list',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = api_client.post(
            statistics_url,
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                redemption_nav_per_unit=100,
                redeemed_units=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_updateWithdrawal_portfolioNotBelongToManager_permissionErrorReturned(
        self, withdrawal, api_client_with_auth_header, snapshot
    ):
        new_portfolio = baker.make('portfolios.portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:withdrawal:withdrawal-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': withdrawal.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                redemption_nav_per_unit=100,
                redeemed_units=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_updateWithdrawal_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        withdrawal,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        new_portfolio = baker.make(
            'portfolios.portfolio',
            portfolio_manager=user,
        )
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:withdrawal:withdrawal-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': withdrawal.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                redemption_nav_per_unit=100,
                redeemed_units=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND
