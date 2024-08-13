from datetime import datetime

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.test import APIClient
from actions.investment_yields.models import InvestmentYield


class TestInvestmentYieldsAPI:
    @pytest.mark.django_db()
    def test_createYield_checkIfItHasBeenCreated_allOK(
        self, api_client_with_auth_header, fund_security, single_portfolio
    ):
        before_create_counter = InvestmentYield.objects.count()
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:yield:yield-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2003, 2, 14, 1, 1, 1)),
                security_id=fund_security.enigma_id,
                total_value=18_000_000,
            ),
        )

        after_create_counter = InvestmentYield.objects.count()
        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_counter == before_create_counter + 1

    @pytest.mark.django_db()
    def test_updateYield_checkIfIfHasBeenUpdated_allOK(
        self,
        investment_yield,
        api_client_with_auth_header,
        fund_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_counter = InvestmentYield.objects.count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:yield:yield-detail',
                kwargs={
                    'uuid': investment_yield.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                security_id=fund_security.enigma_id,
            ),
        )

        after_update_counter = InvestmentYield.objects.all().count()
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_counter - before_update_counter == 0
        assert InvestmentYield.objects.first().total_value == 999_999

    @pytest.mark.django_db()
    def test_deleteYield_checkIfItHasBeenDeleted_allOK(
        self,
        investment_yield,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_counter = InvestmentYield.objects.count()

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:yield:yield-detail',
                kwargs={
                    'uuid': investment_yield.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_counter = InvestmentYield.objects.count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_counter == before_delete_counter - 1

    @pytest.mark.django_db()
    def test_createYield_securityIsNotValid_Error400(
        self,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_counter = InvestmentYield.objects.count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:yield:yield-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                security_id='invalid_security_id',
            ),
        )

        after_create_counter = InvestmentYield.objects.count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert after_create_counter == before_create_counter

    @pytest.mark.django_db()
    def test_createYield_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, fund_security
    ):
        new_user = baker.make('accounts.User')

        api_client = APIClient()
        api_client.force_authenticate(user=new_user)

        response = api_client.post(
            reverse(
                'portfolios:yield:yield-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_security_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                security_id=fund_security.enigma_id,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_updateYield_portfolioNotBelongToManager_permissionErrorReturned(
        self,
        investment_yield,
        api_client_with_auth_header,
        snapshot,
        fund_security,
    ):
        new_portfolio = baker.make('portfolios.Portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:yield:yield-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': investment_yield.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                security_id=fund_security.enigma_id,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_updateYield_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        investment_yield,
        api_client_with_auth_header,
        snapshot,
        user,
        fund_security,
    ):
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:yield:yield-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': investment_yield.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                security_id=fund_security.enigma_id,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_yieldActionExists_updateWithPUT_methodNotAllowed(
        self,
        investment_yield,
        api_client_with_auth_header,
        fund_security,
        portfolio_with_change_data,
        snapshot,
    ):
        response = api_client_with_auth_header.put(
            reverse(
                'portfolios:yield:yield-detail',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                    'uuid': investment_yield.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                security_id=fund_security.enigma_id,
            ),
        )

        assert response.status_code == status.HTTP_405_METHOD_NOT_ALLOWED
        snapshot.assert_match(response.content)

    @pytest.mark.django_db()
    def test_createYield_securityIsOutOfExchangeFund_createdSuccessfully(
        self,
        api_client_with_auth_header,
        out_of_exchange_fund_security,
        single_portfolio,
        snapshot,
    ):
        before_create_counter = InvestmentYield.objects.count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:yield:yield-list',
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                total_value=999_999,
                security_id=out_of_exchange_fund_security.enigma_id,
            ),
        )

        after_create_counter = InvestmentYield.objects.count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_counter == before_create_counter + 1
