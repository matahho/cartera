from rest_framework.permissions import IsAuthenticated
from rest_framework.permissions import BasePermission
from django.conf import settings
from core.utils.get_client_ip import get_client_ip


class HasCarteraAccess(IsAuthenticated):
    def has_permission(self, request, view):
        if not super().has_permission(request, view):
            return False
        return request.has_cartera_access


class IPPermission(BasePermission):
    message = 'IP address not allowed.'

    def has_permission(self, request, view):
        # TODO revert this later
        return True
        if not getattr(view, 'allowed_ips'):
            return False

        if settings.DEBUG:
            return True
        else:
            client_ip = get_client_ip(request)
            return client_ip in view.allowed_ips
