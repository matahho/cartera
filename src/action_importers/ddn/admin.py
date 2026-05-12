from django.contrib import admin

from action_importers.ddn.models import (
    DDNImportRequest,
    SecuritySymbolAlias,
)
from core.admin import (
    superuser_admin_site,
    pm_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class DDNImportRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'portfolio',
        'created',
        'status',
    )
    list_filter = ('portfolio',)

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


class SecuritySymbolAliasPMAdmin(PMAdminDefaultPermissionsMixin, admin.ModelAdmin):
    list_display = ('id', 'text_to_replace', 'replaced_text')

    def has_create_permission(self, request, obj=None):
        return True

    def has_delete_permission(self, request, obj=None):
        return True

    def has_change_permission(self, request, obj=None):
        return True


superuser_admin_site.register(SecuritySymbolAlias, SecuritySymbolAliasPMAdmin)
pm_admin_site.register(SecuritySymbolAlias, SecuritySymbolAliasPMAdmin)
superuser_admin_site.register(DDNImportRequest, DDNImportRequestAdmin)
