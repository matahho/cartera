from django.contrib import admin

from action_importers.dara.models import DaraImportRequest


@admin.register(DaraImportRequest)
class DaraImportRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'portfolio', 'created', 'status')
    list_filter = ('portfolio',)

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False
