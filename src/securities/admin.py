from django.contrib import admin

from core.admin import (
    pm_admin_site,
    superuser_admin_site,
    PMAdminDefaultPermissionsMixin,
)
from securities.models import Security


class SecurityPMAdmin(PMAdminDefaultPermissionsMixin, admin.ModelAdmin):
    search_fields = ['symbol', 'name']

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


superuser_admin_site.register(Security, SecurityPMAdmin)
pm_admin_site.register(Security, SecurityPMAdmin)
