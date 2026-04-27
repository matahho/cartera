from django.contrib import admin

from action_importers.ddn.models import (
    DDNImportRequest,
    SecuritySymbolAlias,
)
from core.admin import superuser_admin_site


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


class SecuritySymbolAliasAdmin(admin.ModelAdmin):
    list_display = ('id', 'text_to_replace', 'replaced_text')


superuser_admin_site.register(SecuritySymbolAlias, SecuritySymbolAliasAdmin)
superuser_admin_site.register(DDNImportRequest, DDNImportRequestAdmin)
