from datetime import datetime
from unittest import mock

import pytest
from model_bakery import baker
from rest_framework import status
from rest_framework.reverse import reverse

from actions.sales.models import Sale


@mock.patch(
    'action_importers.meeting_appliers.base_meeting_applier.BaseMeetingApplier._get_meetings_from_core_api',
    lambda x, y, z: [],
)
class TestSaleActionAPI:
    @pytest.mark.django_db()
    def test_createSale_checkIfCreated_allOK(
        self,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_count = Sale.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:sale:sale-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                volume=200,
                total_value=200 * 100,
                security_id=determined_security.enigma_id,
            ),
        )

        after_create_count = Sale.objects.all().count()

        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1

    @pytest.mark.django_db()
    def test_updateSale_checkIfUpdated_allOK(
        self,
        sale,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_update_count = Sale.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:sale:sale-detail',
                kwargs={
                    'uuid': sale.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=100 * 200,
                volume=200,
                security_id=determined_security.enigma_id,
            ),
        )

        after_update_count = Sale.objects.all().count()
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0

    @pytest.mark.django_db()
    def test_saleActionExists_updateSaleAction_negativeCommissionBreakdownReturnedAsAbsolute(
        self,
        sale,
        api_client_with_auth_header,
        portfolio_with_change_data,
    ):
        sale.rayan_commission_amount = -30
        sale.tax_commission_amount = -40
        sale.save()

        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:sale:sale-detail',
                kwargs={
                    'uuid': sale.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(sale.datetime),
            ),
        )

        commissions = response.json()['commissions']
        assert response.status_code == status.HTTP_200_OK
        assert commissions['rayan_commission_amount'] == 30
        assert commissions['tax_commission_amount'] == 40

    @pytest.mark.django_db()
    def test_deleteSale_checkIfDeleted_allOK(
        self,
        sale,
        api_client_with_auth_header,
        portfolio_with_change_data,
        snapshot,
    ):
        before_delete_count = Sale.objects.all().count()

        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:sale:sale-detail',
                kwargs={
                    'uuid': sale.uuid,
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            )
        )

        after_delete_count = Sale.objects.all().count()
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1

    @pytest.mark.django_db()
    def test_createSale_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        statistics_url = reverse(
            'portfolios:sale:sale-list',
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.post(
            statistics_url,
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=100 * 200,
                volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_createSale_securityNotValid_400(
        self,
        api_client_with_auth_header,
        determined_security,
        portfolio_with_change_data,
        snapshot,
    ):
        before_create_count = Sale.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:sale:sale-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                volume=200,
                total_value=100 * 200,
                security_id='invalid_enigma_id',
            ),
        )

        after_create_count = Sale.objects.all().count()

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert after_create_count - before_create_count == 0

    @pytest.mark.django_db()
    def test_updateSale_portfolioNotBelongToManager_permissionErrorReturned(
        self,
        sale,
        api_client_with_auth_header,
        snapshot,
        portfolio_with_security_change_data,
    ):
        new_portfolio = baker.make('portfolios.Portfolio')
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:sale:sale-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': sale.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                total_value=200 * 100,
                volume=200,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_updateSale_portfolioIDIncorrectButBelongToManager_NotFound(
        self,
        sale,
        api_client_with_auth_header,
        snapshot,
        portfolio_with_security_change_data,
        user,
    ):
        new_portfolio = baker.make('portfolios.Portfolio', portfolio_manager=user)
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:sale:sale-detail',
                kwargs={
                    'portfolio_uuid': new_portfolio.uuid,
                    'uuid': sale.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                inoperative_price=100,
                volume=200,
                total_value=200 * 100,
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_404_NOT_FOUND
