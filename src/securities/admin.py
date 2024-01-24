from django.contrib import admin

from core.admin import market_admin_site
from securities.models import Security, SecurityChange

admin.site.register(Security)

admin.site.register(SecurityChange)


class SecurityMarketAdmin(admin.ModelAdmin):
    search_fields = ['symbol', 'name']

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


market_admin_site.register(Security, SecurityMarketAdmin)
