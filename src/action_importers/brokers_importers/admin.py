from django.contrib import admin

from action_importers.brokers_importers.models import (
    BrokerTradeImportRequest,
    SahraSecurityMap,
)
from core.admin import (
    superuser_admin_site,
    pm_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class BrokerTradeImportRequestAdmin(admin.ModelAdmin):
    list_display = (
        'id',
        'uuid',
        'portfolio',
        'created',
        'status',
        'apply_dps',
        'apply_capital_raise',
        'broker',
        'oms',
    )
    list_filter = ('portfolio', 'broker')

    def oms(self, obj: BrokerTradeImportRequest):
        return obj.broker.oms

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False


class SahraSecurityMapAdmin(PMAdminDefaultPermissionsMixin, admin.ModelAdmin):
    list_display = ('id', 'security', 'security_name')
    autocomplete_fields = ('security',)


superuser_admin_site.register(BrokerTradeImportRequest, BrokerTradeImportRequestAdmin)
superuser_admin_site.register(SahraSecurityMap, SahraSecurityMapAdmin)
pm_admin_site.register(SahraSecurityMap, SahraSecurityMapAdmin)
