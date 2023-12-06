from unittest import mock

import pytest
from rest_framework import status
from rest_framework.reverse import reverse
from rest_framework.views import APIView
from rest_framework.test import APIClient

from accounts.auth import CarteraJWTLocalAuth, CarteraJWTAuth


@mock.patch.object(APIView, 'authentication_classes', new=[CarteraJWTAuth])
class TestCarteraJWTAuthenticate:
    @pytest.mark.django_db()
    def test_tokenIsValidUserHaveAccessToCartera_authenticateUserCreatePortfolio_allOK(
        self, api_client_with_auth_header, user
    ):
        with mock.patch(
            'accounts.auth.get_authentication_from_core',
            return_value=(
                {
                    'data': {
                        'token_is_valid': True,
                        'user_id': user.enigma_id,
                        'has_cartera_access': True,
                    },
                    'message': '',
                    'status': 'succeed',
                },
                200,
            ),
        ):
            response = api_client_with_auth_header.post(reverse('accounts:check-auth'))
            assert response.status_code == status.HTTP_201_CREATED

    @pytest.mark.django_db()
    def test_tokenIsValidUserDoesNotHaveAccessToCartera_authenticateUserCreatePortfolio_forbidden(
        self, api_client_with_auth_header, user
    ):
        with mock.patch(
            'accounts.auth.get_authentication_from_core',
            return_value=(
                {
                    'data': {
                        'token_is_valid': True,
                        'user_id': user.enigma_id,
                        'has_cartera_access': False,
                    },
                    'message': '',
                    'status': 'succeed',
                },
                200,
            ),
        ):
            response = api_client_with_auth_header.post(reverse('accounts:check-auth'))
            assert response.status_code == status.HTTP_403_FORBIDDEN

    @pytest.mark.django_db()
    def test_tokenInvalid_authenticateUserCreatePortfolio_unAuthorized(
        self, api_client_with_auth_header
    ):
        with mock.patch(
            'accounts.auth.get_authentication_from_core',
            return_value=(
                {'data': {'token_is_valid': False}, 'message': '', 'status': 'succeed'},
                200,
            ),
        ):
            response = api_client_with_auth_header.post(reverse('accounts:check-auth'))

            assert response.status_code == status.HTTP_401_UNAUTHORIZED


@mock.patch.object(APIView, 'authentication_classes', new=[CarteraJWTLocalAuth])
class TestCarteraJWTLocalAuthenticate:
    @pytest.mark.django_db()
    def test_tokenIsValid_authenticateUserCreatePortfolio_allOK(
        self, api_client_with_auth_header
    ):
        response = api_client_with_auth_header.post(reverse('accounts:check-auth'))

        assert response.status_code == status.HTTP_201_CREATED

    @pytest.mark.django_db()
    def test_noToken_authenticateUserCreatePortfolio_unauthorized(self):
        api_client_without_auth_header = APIClient()
        response = api_client_without_auth_header.post(reverse('accounts:check-auth'))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
