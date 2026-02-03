import pytest
from datetime import datetime
from rest_framework import status
from rest_framework.reverse import reverse
from actions.cost_amendments.models import CostAmendment
from balance.models import BalanceChange


class TestCostAmendmentAPI:
    list_url_name = 'portfolios:cost-amendments:cost-amendments-list'

    detail_url_name = 'portfolios:cost-amendments:cost-amendments-detail'

    @pytest.mark.django_db()
    def test_callCreateCostAmendmentAPI_checkIfCreated_allOK(
        self, api_client_with_auth_header, single_portfolio, determined_security
    ):
        before_create_count = CostAmendment.objects.all().count()

        response = api_client_with_auth_header.post(
            reverse(
                self.list_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                change_amount=1000,
                security_id=determined_security.enigma_id,
            ),
        )

        after_create_count = CostAmendment.objects.all().count()
        assert response.status_code == status.HTTP_201_CREATED
        assert after_create_count - before_create_count == 1

    @pytest.mark.django_db()
    def test_updateCostAmendmentAPICalled_checkIfUpdated_allOK(
        self,
        cost_amendment,
        api_client_with_auth_header,
        single_portfolio,
        snapshot,
    ):
        before_update_count = CostAmendment.objects.all().count()

        response = api_client_with_auth_header.patch(
            reverse(
                self.detail_url_name,
                kwargs={
                    'uuid': cost_amendment.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
            ),
        )

        after_update_count = CostAmendment.objects.all().count()
        cost_amendment.refresh_from_db()
        balance_change = BalanceChange.objects.get(action=cost_amendment)

        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_200_OK
        assert after_update_count - before_update_count == 0
        assert balance_change.change_amount == -1000

    @pytest.mark.django_db()
    def test_deleteCostAmendmentAPICalled_checkIfDeleted_allOK(
        self,
        cost_amendment,
        api_client_with_auth_header,
        single_portfolio,
    ):
        before_delete_count = CostAmendment.objects.all().count()

        response = api_client_with_auth_header.delete(
            reverse(
                self.detail_url_name,
                kwargs={
                    'uuid': cost_amendment.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )

        after_delete_count = CostAmendment.objects.all().count()
        balance_change_queryset = BalanceChange.objects.filter(action=cost_amendment)
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert after_delete_count - before_delete_count == -1
        assert not balance_change_queryset.exists()

    @pytest.mark.django_db()
    def test_createCostAmendment_managerNotOwnerOfPortfolio_permissionErrorReturned(
        self, snapshot, portfolio_with_security_change_data, random_ass_api_client
    ):
        url = reverse(
            self.list_url_name,
            kwargs={'portfolio_uuid': portfolio_with_security_change_data.uuid},
        )
        response = random_ass_api_client.post(
            url,
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                amount=1000,
            ),
        )
        assert response.status_code == status.HTTP_404_NOT_FOUND

    @pytest.mark.django_db()
    def test_callCreateCostAmendmentAPI_securityIDDoesNotExists_404Returned(
        self, api_client_with_auth_header, single_portfolio
    ):
        response = api_client_with_auth_header.post(
            reverse(
                self.list_url_name,
                kwargs={
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime(2023, 1, 5, 12, 0, 0)),
                change_amount=1000,
                security_id='Random-Wrong-SecurityID',
            ),
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
