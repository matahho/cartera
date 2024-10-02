from django.contrib import admin

from action_importers.ddn.models import DDNImportRequest, SecuritySymbolAlias


@admin.register(DDNImportRequest)
class DDNImportRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'portfolio', 'created', 'status')

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


admin.site.register(SecuritySymbolAlias)
