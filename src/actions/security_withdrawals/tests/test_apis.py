from datetime import datetime
from unittest import mock

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from actions.security_withdrawals.models import SecurityWithdrawal


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
class TestSecurityWithdrawalAPI:
    @pytest.mark.django_db()
    def test_portfolioExists_createAPICalled_securityWithdrawalCreated(
        self,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_count = SecurityWithdrawal.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:security-withdrawals:security-withdrawals-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                withdrawal_price=100,
                total_paid_amount=200 * 100,
                withdrawal_volume=200,
                security_id=determined_security.enigma_id,
                redemption_nav_per_unit=100,
            ),
        )

        after_create_count = SecurityWithdrawal.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_securityWithdrawalExists_updateSecurityWithdrawal_securityWithdrawalUpdatedCorrectly(
        self,
        security_withdrawal,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_count = SecurityWithdrawal.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:security-withdrawals:security-withdrawals-detail',
                kwargs={
                    'uuid': security_withdrawal.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                withdrawal_price=100,
                total_paid_amount=100 * 200,
                withdrawal_volume=200,
                redemption_nav_per_unit=170,
            ),
        )

        after_update_count = SecurityWithdrawal.objects.all().count()
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0

    @pytest.mark.django_db()
    def test_securityWithdrawalExists_deleteSecurityWithdrawal_securityWithdrawalDeleted(
        self,
        security_withdrawal,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_count = SecurityWithdrawal.objects.all().count()

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:security-withdrawals:security-withdrawals-detail',
                kwargs={
                    'uuid': security_withdrawal.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_count = SecurityWithdrawal.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1

    @pytest.mark.django_db()
    def test_createSecurityWithdrawal_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        statistics_url = reverse(
            'portfolios:security-withdrawals:security-withdrawals-list',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.post(
            statistics_url,
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                withdrawal_price=100,
                total_paid_amount=200 * 100,
                withdrawal_volume=200,
                redemption_nav_per_unit=100,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_createSecurityWithdrawal_securityNotValid_400(
        self,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_count = SecurityWithdrawal.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:security-withdrawals:security-withdrawals-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                withdrawal_price=100,
                total_paid_amount=200 * 100,
                withdrawal_volume=200,
                security_id='invalid_enigma_id',
                redemption_nav_per_unit=100,
            ),
        )

        after_create_count = SecurityWithdrawal.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert after_create_count - before_create_count == 0

    @pytest.mark.django_db()
    def test_updateSecurityWithdrawal_portfolioNotBelongToManager_permissionErrorReturned(
        self,
        security_withdrawal,
        api_client_with_auth_header,
        snapshot,
        portfolio_with_security_change_data,
    ):
        new_portfolio = baker.make('portfolios.Portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:security-withdrawals:security-withdrawals-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': security_withdrawal.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                withdrawal_price=100,
                total_paid_amount=100 * 200,
                withdrawal_volume=200,
                redemption_nav_per_unit=110,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_updateSecurityWithdrawal_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        security_withdrawal,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:security-withdrawals:security-withdrawals-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': security_withdrawal.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                withdrawal_price=100,
                total_paid_amount=100 * 200,
                withdrawal_volume=200,
                redemption_nav_per_unit=100,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND
