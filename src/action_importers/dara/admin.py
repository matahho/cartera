from django.contrib import admin

from action_importers.dara.models import DaraImportRequest
from core.admin import superuser_admin_site


class DaraImportRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'portfolio', 'created', 'status')
    list_filter = ('portfolio',)

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


superuser_admin_site.register(DaraImportRequest, DaraImportRequestAdmin)
