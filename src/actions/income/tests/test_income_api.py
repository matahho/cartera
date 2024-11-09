import datetime

import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.income.models import Income


class TestIncomeAPI:
    @pytest.mark.django_db()
    def test_noActionExists_createAPICalledToCreateIncome_newIncomeCreated(
        self, single_portfolio, api_client_with_auth_header
    ):
        api_client_with_auth_header.post(
            reverse(
                'portfolios:incomes:incomes-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data=dict(
                datetime=datetime.datetime(2020, 1, 1, 12, 30, 0),
                amount=19_000,
                portfolio_manager_description='Test description',
            ),
        )
        assert Income.objects.count() == 1
        income_ = Income.objects.first()
        assert income_.portfolio_manager_description == 'Test description'
        assert income_.amount == 19_000

    @pytest.mark.django_db()
    def test_incomeActionExists_tryToUpdateIncomeUsingAPI_updatedCorrectly(
        self, income, api_client_with_auth_header, single_portfolio, snapshot
    ):
        response = api_client_with_auth_header.patch(
            reverse(
                'portfolios:incomes:incomes-detail',
                kwargs={
                    'uuid': income.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
            data=dict(
                amount=200,
                portfolio_manager_description='Random very new description',
            ),
        )
        assert Income.objects.count() == 1
        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.content)
        assert (
            Income.objects.first().portfolio_manager_description
            == 'Random very new description'
        )
        assert Income.objects.first().amount == 200

    @pytest.mark.django_db()
    def test_incomeActionExists_deleteAPICalled_actionDeleted(
        self, income, api_client_with_auth_header, snapshot, single_portfolio
    ):
        assert Income.objects.count() == 1
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:incomes:incomes-detail',
                kwargs={
                    'uuid': income.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            )
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        snapshot.assert_match(response.content)
        assert Income.objects.count() == 0

    @pytest.mark.django_db()
    def test_noActionExists_tryToCreateIncomeWithInvalidAmount_properErrorRaised(
        self, api_client_with_auth_header, single_portfolio, snapshot
    ):
        response = api_client_with_auth_header.post(
            reverse(
                'portfolios:incomes:incomes-list',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
            data=dict(
                datetime=datetime.datetime(2020, 1, 1, 12, 30, 0),
                amount=-19_000,
                portfolio_manager_description='Test description',
            ),
        )
        assert Income.objects.count() == 0
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_400_BAD_REQUEST

    @pytest.mark.django_db()
    def test_noActionExists_tryToCreateNewIncomeButManagerNotOwnerOfPortfolio_permissionErrorRaised(
        self,
        snapshot,
        portfolio_with_security_change_data,
        random_ass_api_client,
    ):
        response = random_ass_api_client.post(
            reverse(
                'portfolios:incomes:incomes-list',
                kwargs={
                    'portfolio_uuid': portfolio_with_security_change_data.uuid,
                },
            ),
            data=dict(
                datetime=str(datetime.datetime(2003, 2, 14, 1, 1, 1)),
                amount=20000,
                portfolio_manager_description='Test description',
            ),
        )
        snapshot.assert_match(response.content)
        assert response.status_code == status.HTTP_403_FORBIDDEN
