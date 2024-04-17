from datetime import datetime

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient

from actions.deposits.models import Deposit


class TestDepositActionAPI:
    @pytest.mark.django_db()
    def test_createDeposit_checkIfCreated_allOK(
        self,
        api_client_with_auth_header,
        portfolio_with_change_data,
    ):
        before_create_count = Deposit.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:deposit:deposit-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                issuance_nav_per_unit=100,
                issued_units=200,
            ),
        )

        after_create_count = Deposit.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1

    @pytest.mark.django_db()
    def test_updateDeposit_checkIfUpdated_allOK(
        self,
        deposit,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_count = Deposit.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:deposit:deposit-detail',
                kwargs={
                    'uuid': deposit.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                issuance_nav_per_unit=100,
                issued_units=200,
            ),
        )

        after_update_count = Deposit.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0

    @pytest.mark.django_db()
    def test_deleteDeposit_checkIfDeleted_allOK(
        self,
        deposit,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_count = Deposit.objects.all().count()

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:deposit:deposit-detail',
                kwargs={
                    'uuid': deposit.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_count = Deposit.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1

    @pytest.mark.django_db()
    def test_createDeposit_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data
    ):
        new_user = baker.make('accounts.User')
        api_client = APIClient()
        api_client.force_authenticate(user=new_user)
        statistics_url = reverse(
            'portfolios:deposit:deposit-list',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = api_client.post(
            statistics_url,
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                issuance_nav_per_unit=100,
                issued_units=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_updateDeposit_portfolioNotBelongToManager_permissionErrorReturned(
        self, deposit, api_client_with_auth_header, snapshot
    ):
        new_portfolio = baker.make('portfolios.Portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:deposit:deposit-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': deposit.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                issuance_nav_per_unit=100,
                issued_units=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_updateDeposit_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        deposit,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:deposit:deposit-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': deposit.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                issuance_nav_per_unit=100,
                issued_units=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND
