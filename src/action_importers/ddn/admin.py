from django.contrib import admin

from action_importers.ddn.models import DDNImportRequest, SecuritySymbolAlias


@admin.register(DDNImportRequest)
class DDNImportRequestAdmin(admin.ModelAdmin):
    list_display = ('id', 'portfolio', 'created', 'status')
    list_filter = ('portfolio',)

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


@admin.register(SecuritySymbolAlias)
class SecuritySymbolAliasAdmin(admin.ModelAdmin):
    list_display = ('id', 'text_to_replace', 'replaced_text')
