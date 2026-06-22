from django.contrib import admin

from action_importers.brokers_importers.models import (
    SahraSecurityMap,
)
from core.admin import (
    superuser_admin_site,
    pm_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class SahraSecurityMapPMAdmin(PMAdminDefaultPermissionsMixin, admin.ModelAdmin):
    list_display = ('id', 'security', 'security_name')
    autocomplete_fields = ('security',)

    def has_change_permission(self, request, obj=...):
        return True

    def has_delete_permission(self, request, obj=...):
        return True

    def has_add_permission(self, request, obj=...):
        return True


superuser_admin_site.register(SahraSecurityMap, SahraSecurityMapPMAdmin)
pm_admin_site.register(SahraSecurityMap, SahraSecurityMapPMAdmin)
