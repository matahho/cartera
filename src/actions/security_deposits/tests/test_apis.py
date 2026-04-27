from datetime import datetime
from unittest import mock

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from actions.security_deposits.models import SecurityDeposit


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
class TestSecurityDepositAPI:
    @pytest.mark.django_db()
    def test_portfolioExists_createAPICalled_securityDepositCreated(
        self,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_count = SecurityDeposit.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:security-deposits:security-deposits-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                deposit_price=100,
                total_paid_amount=200 * 100,
                deposit_volume=200,
                security_id=determined_security.enigma_id,
                issuance_nav_per_unit=100,
            ),
        )

        after_create_count = SecurityDeposit.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_securityDepositExists_updateSecurityDeposit_securityDepositUpdatedCorrectly(
        self,
        security_deposit,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_count = SecurityDeposit.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:security-deposits:security-deposits-detail',
                kwargs={
                    'uuid': security_deposit.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                deposit_price=100,
                total_paid_amount=100 * 200,
                deposit_volume=200,
                issuance_nav_per_unit=150,
            ),
        )

        after_update_count = SecurityDeposit.objects.all().count()
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0

    @pytest.mark.django_db()
    def test_securityDepositExists_deleteSecurityDeposit_securityDepositDeleted(
        self,
        security_deposit,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_count = SecurityDeposit.objects.all().count()

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:security-deposits:security-deposits-detail',
                kwargs={
                    'uuid': security_deposit.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_count = SecurityDeposit.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1

    @pytest.mark.django_db()
    def test_createSecurityDeposit_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        statistics_url = reverse(
            'portfolios:security-deposits:security-deposits-list',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.post(
            statistics_url,
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                deposit_price=100,
                total_paid_amount=200 * 100,
                deposit_volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_createSecurityDeposit_securityNotValid_400(
        self,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_count = SecurityDeposit.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:security-deposits:security-deposits-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                deposit_price=100,
                total_paid_amount=200 * 100,
                deposit_volume=200,
                security_id='invalid_enigma_id',
                issuance_nav_per_unit=100,
            ),
        )

        after_create_count = SecurityDeposit.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert after_create_count - before_create_count == 0

    @pytest.mark.django_db()
    def test_updateSecurityDeposit_portfolioNotBelongToManager_permissionErrorReturned(
        self,
        security_deposit,
        api_client_with_auth_header,
        snapshot,
        portfolio_with_security_change_data,
    ):
        new_portfolio = baker.make('portfolios.Portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:security-deposits:security-deposits-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': security_deposit.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                deposit_price=100,
                total_paid_amount=100 * 200,
                deposit_volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_updateSecurityDeposit_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        security_deposit,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:security-deposits:security-deposits-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': security_deposit.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                deposit_price=100,
                total_paid_amount=100 * 200,
                deposit_volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND
