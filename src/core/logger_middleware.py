import json
import logging
import time
import uuid

from django.utils.deprecation import MiddlewareMixin

logger = logging.getLogger('api_logger')

API_PREFIX = '/api/'


class RequestResponseLoggingMiddleware(MiddlewareMixin):
    def process_request(self, request):
        if not request.path.startswith(API_PREFIX):
            return
        request.start_time = time.time()
        request.request_id = str(uuid.uuid4())

        content_type = request.headers.get('Content-Type', '').lower()

        if 'application/json' in content_type:
            try:
                body_content = json.loads(request.body.decode('utf-8') or '{}')
                body_type = 'json'
            except Exception:
                body_content = '<invalid json>'
                body_type = 'json (parse failed)'
        elif 'multipart/form-data' in content_type:
            body_type = 'multipart/form-data'
            body_content = {
                'form_fields': list(request.POST.keys()),
                'file_fields': list(request.FILES.keys()),
                'file_sizes': {k: len(v) for k, v in request.FILES.items()},
            }
        else:
            try:
                body_content = request.body.decode('utf-8', errors='replace')[:2000]
                body_type = content_type or 'unknown'
            except Exception:
                body_content = '<binary or undecodable content>'
                body_type = 'binary/unknown'

        logger.info(
            'API request',
            extra={
                'method': request.method,
                'path': request.get_full_path(),
                'headers': dict(request.headers),
                'body_type': body_type,
                'body': body_content,
                'request_id': request.request_id,
                'user': getattr(request.user, 'id', None),
            },
        )

    def process_response(self, request, response):
        if not request.path.startswith(API_PREFIX):
            return response

        duration = None
        if hasattr(request, 'start_time'):
            duration = time.time() - request.start_time

        try:
            resp = response.content.decode('utf-8')
            if len(resp) > 4000:
                response_body = resp[:4000] + '...(truncated)'
            else:
                response_body = (
                    json.loads(resp)
                    if response.get('Content-Type') == 'application/json'
                    else '<invalid json>'
                )
        except Exception:
            response_body = None

        logger.info(
            'API response',
            extra={
                'method': request.method,
                'path': request.get_full_path(),
                'status_code': response.status_code,
                'response_body': response_body,
                'request_id': getattr(request, 'request_id'),
                'duration_ms': int(duration * 1000) if duration else None,
            },
        )

        return response
