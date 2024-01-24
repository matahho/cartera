from django.contrib import admin
from django.contrib.auth.models import Group


class MarketAdminSite(admin.AdminSite):
    site_header = 'Cartera Market administration'
    site_title = 'Cartera Market site admin'
    ADMIN_GROUP_NAME = 'market'

    def has_permission(self, request):
        has_permission = super().has_permission(request)
        if has_permission:
            return (
                request.user.is_superuser
                or Group.objects.filter(
                    user=request.user, name=self.ADMIN_GROUP_NAME
                ).exists()
            )

        return False


market_admin_site = MarketAdminSite(name='Market Admin')
