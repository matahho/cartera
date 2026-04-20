from django.http import JsonResponse
from django.db import connections
from django.db.utils import OperationalError


def readiness_probe(request):
    try:
        db_conn = connections['default']
        db_conn.cursor()
    except OperationalError:
        return JsonResponse({'status': 'fail', 'reason': 'db not ready'}, status=503)

    return JsonResponse({'status': 'ok'}, status=200)
