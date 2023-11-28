from rest_framework.permissions import IsAuthenticated


class HasCarteraAccess(IsAuthenticated):
    def has_permission(self, request, view):
        print('************************************************')
        print(request.has_cartera_access)
        if not super().has_permission(request, view):
            return False
        return request.has_cartera_access
