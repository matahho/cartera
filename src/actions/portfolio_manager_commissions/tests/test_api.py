from datetime import datetime

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from actions.portfolio_manager_commissions.models import PortfolioManagerCommission
from balance.models import BalanceChange


class TestPortfolioManagerCommissionAPI:
    portfolio_manager_commission_list_url_name = (
        'portfolios:portfolio-manager-commissions:' 'portfolio-manager-commissions-list'
    )
    portfolio_manager_commission_detail_url_name = (
        'portfolios:portfolio-manager-commissions:'
        'portfolio-manager-commissions-detail'
    )

    @pytest.mark.django_db()
    def test_createPortfolioManagerCommissionAPI_checkIfCreated_allOK(
        self,
        api_client_with_auth_header,
        portfolio_with_change_data,
    ):
        before_create_count = PortfolioManagerCommission.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                self.portfolio_manager_commission_list_url_name,
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                amount=1000,
                portfolio_manager_description='There is a sample description',
            ),
        )

        after_create_count = PortfolioManagerCommission.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1

    @pytest.mark.django_db()
    def test_updatePortfolioManagerCommission_checkIfUpdated_allOK(
        self,
        portfolio_manager_commission,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_count = PortfolioManagerCommission.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                self.portfolio_manager_commission_detail_url_name,
                kwargs={
                    'uuid': portfolio_manager_commission.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                amount=2000,
                portfolio_manager_description='There is a sample description',
            ),
        )

        after_update_count = PortfolioManagerCommission.objects.all().count()
        portfolio_manager_commission.refresh_from_db()
        balance_change = BalanceChange.objects.get(action=portfolio_manager_commission)

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0
        assert portfolio_manager_commission.amount == 2000
        assert balance_change.change_amount == -2000

    @pytest.mark.django_db()
    def test_deletePortfolioManagerCommission_checkIfDeleted_allOK(
        self,
        portfolio_manager_commission,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_count = PortfolioManagerCommission.objects.all().count()

        response = api_client_with_auth_header.delete(
            reverse(
                self.portfolio_manager_commission_detail_url_name,
                kwargs={
                    'uuid': portfolio_manager_commission.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_count = PortfolioManagerCommission.objects.all().count()
        balance_change_queryset = BalanceChange.objects.filter(
            action=portfolio_manager_commission
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1
        assert not balance_change_queryset.exists()

    @pytest.mark.django_db()
    def test_createPortfolioManagerCommission_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        url = reverse(
            self.portfolio_manager_commission_list_url_name,
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.post(
            url,
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                amount=1000,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    #
    @pytest.mark.django_db()
    def test_updatePortfolioManagerCommission_portfolioNotBelongToManager_permissionErrorReturned(
        self, portfolio_manager_commission, api_client_with_auth_header, snapshot
    ):
        new_portfolio = baker.make('portfolios.Portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                self.portfolio_manager_commission_detail_url_name,
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': portfolio_manager_commission.uuid,
                },
            ),
            data=dict(datetime=str(datetime(2023, 1, 5, 12, 0, 0)), amount=3000),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_updatePortfolioManagerCommission_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        portfolio_manager_commission,
        api_client_with_auth_header,
        snapshot,
        user,
    ):
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)
        response = api_client_with_auth_header.patch(
            reverse(
                self.portfolio_manager_commission_detail_url_name,
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': portfolio_manager_commission.uuid,
                },
            ),
            data=dict(datetime=str(datetime(2023, 1, 5, 12, 0, 0)), amount=3000),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_portfolioManagerCommisionExists_descriptionAdded_descriptionUpdatedAccordinglyInGeneralActionSerializer(
        self,
        portfolio_manager_commission,
        snapshot,
        api_client_with_auth_header,
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            ),
        )

        assert (
            response.json().get('results')[0].get('description')
            == 'Withdraw 1000.0 Rials from portfolio as portfolio manager commission.'
        )

        portfolio_manager_commission.portfolio_manager_description = (
            'Some Extra Explanations'
        )
        portfolio_manager_commission.save()

        response = api_client_with_auth_header.get(
            reverse(
                'accounts:actions-list',
            ),
        )

        assert (
            response.json().get('results')[0].get('description')
            == 'Withdraw 1000.0 Rials from portfolio for Some Extra Explanations.'
        )
