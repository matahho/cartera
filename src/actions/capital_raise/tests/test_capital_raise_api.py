import pytest
from rest_framework import status
from rest_framework.reverse import reverse

from actions.capital_raise.models import CapitalRaise, CapitalRaiseRegistration


class TestCapitalRaiseAPI:
    @pytest.mark.django_db()
    def test_capitalRaiseExists_deleteAPICalled_capitalRaisedDeleted(
        self, single_portfolio, capital_raise, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:capital-raises:capital-raises-detail',
                kwargs={
                    'uuid': capital_raise.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CapitalRaise.objects.exists()


class TestCapitalRaiseRegistrationAPI:
    @pytest.mark.django_db()
    def test_capitalRaiseRegistrationExists_deleteAPICalled_capitalRaisedRegistrationDeleted(
        self, single_portfolio, capital_raise_registration, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.delete(
            reverse(
                'portfolios:capital-raises:capital-raise-registrations-detail',
                kwargs={
                    'uuid': capital_raise_registration.uuid,
                    'portfolio_uuid': single_portfolio.uuid,
                },
            ),
        )
        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert not CapitalRaiseRegistration.objects.exists()
