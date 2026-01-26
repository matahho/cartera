import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient


class TestActionTypeList:
    @pytest.mark.django_db
    def test_thereAreSomeActions_actionTypeListAPICalled_responseReturnedAllActions(
        self, snapshot, api_client_with_auth_header, single_portfolio
    ):
        response = api_client_with_auth_header.get(
            reverse(
                'portfolios:actions:action-types',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            ),
        )

        assert response.status_code == status.HTTP_200_OK
        snapshot.assert_match(response.json())

    @pytest.mark.django_db
    def test_unAuthUserExists_actionTypeListAPICalled_errorReturned(
        self, snapshot, single_portfolio
    ):
        api_client_without_auth_header = APIClient()
        response = api_client_without_auth_header.get(
            reverse(
                'portfolios:actions:action-types',
                kwargs={'portfolio_uuid': single_portfolio.uuid},
            )
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        snapshot.assert_match(response.json())
