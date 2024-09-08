from django.db import IntegrityError
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework.response import Response as DRF_response
from rest_framework import status

from django.core import exceptions
from django.views import View
from django.http import response


def exception_handler(exc: Exception, context: View) -> [response, None]:
    response = drf_exception_handler(exc, context)

    if isinstance(exc, exceptions.ValidationError):
        data = exc.message_dict
        return DRF_response(
            data=data,
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, IntegrityError):
        return DRF_response(
            data={'detail': {'non_field_error': 'Error'}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    return response
