import logging

from django.core import exceptions
from django.db import IntegrityError
from rest_framework import status
from rest_framework.response import Response as DRF_response
from rest_framework.views import exception_handler as drf_exception_handler

logger = logging.getLogger('api_logger')


def exception_handler(exc: Exception, context):
    resp = drf_exception_handler(exc, context)
    request = context.get('request')

    if isinstance(exc, exceptions.ValidationError):
        data = exc.message_dict
        return DRF_response(
            data=data,
            status=status.HTTP_400_BAD_REQUEST,
        )

    if isinstance(exc, IntegrityError):
        logger.warning(
            'IntegrityError',
            extra={
                'request_id': getattr(request, 'request_id', None),
                'path': request.get_full_path() if request else None,
                'method': request.method if request else None,
                'exception': str(exc),
                'view': (
                    context.get('view').__class__.__name__
                    if context.get('view')
                    else None
                ),
            },
        )
        return DRF_response(
            data={'detail': {'non_field_error': 'Error'}},
            status=status.HTTP_400_BAD_REQUEST,
        )

    logger.error(
        'API Exception',
        extra={
            'request_id': getattr(request, 'request_id', None),
            'path': request.get_full_path() if request else None,
            'method': request.method if request else None,
            'exception': str(exc),
            'view': (
                context.get('view').__class__.__name__ if context.get('view') else None
            ),
        },
        exc_info=False,
    )

    return resp
