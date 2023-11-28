from typing import Optional, Tuple

import requests
from django.conf import settings
from rest_framework import status
from rest_framework.authentication import SessionAuthentication
from rest_framework.exceptions import APIException
from rest_framework.request import Request
from rest_framework_simplejwt.authentication import JWTAuthentication, AuthUser
from rest_framework_simplejwt.settings import api_settings
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.tokens import Token


class CarteraSessionAuthentication(SessionAuthentication):
    def authenticate(self, request):
        request._request.has_cartera_access = True
        return super().authenticate(request)


class CarteraJWTLocalAuth(JWTAuthentication):
    def authenticate(self, request: Request) -> Optional[Tuple[AuthUser, Token]]:
        user, token = super().authenticate(request)
        if user:
            request._request.has_cartera_access = True

        return user, token


class CarteraJWTAuth(JWTAuthentication):
    def authenticate(self, request: Request) -> Optional[Tuple[AuthUser, Token]]:
        header = self.get_header(request)
        if header is None:
            return None

        raw_token = self.get_raw_token(header)

        if raw_token is None:
            return None

        token = AccessToken(token=raw_token, verify=False)

        response_data = self.authenticate_from_core(token)

        if response_data.get('token_is_valid'):
            request.has_cartera_access = response_data.get('has_cartera_access')
            return self.get_user(response_data.get('user_id')), token

        return None

    def get_user(self, user_id: int) -> AuthUser:
        """
        Create or find and return a user using the user ID.
        """
        user, __ = self.user_model.objects.get_or_create(
            **{api_settings.USER_ID_FIELD: user_id}
        )

        return user

    def authenticate_from_core(self, token):
        response, status_code = get_authentication_from_core(token)

        if status_code != status.HTTP_200_OK:
            raise CoreAuthenticationAPIException()

        return response.get('data')


def get_authentication_from_core(token):
    url = f'{settings.ENIGMA_CORE_BASE_URL}/api/v1/{settings.ENIGMA_CORE_INTERNAL_AUTH_PATH}/'
    response = requests.get(
        url,
        headers={'Authorization': f'Bearer {settings.ENIGMA_API_KEY}'},
        params={'token': token},
    )

    return response.json(), response.status_code


class CoreAuthenticationAPIException(APIException):
    pass
