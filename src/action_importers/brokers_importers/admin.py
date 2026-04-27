from django.contrib import admin
from action_importers.brokers_importers.models import BrokerTradeImportRequest
from core.admin import superuser_admin_site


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


superuser_admin_site.register(BrokerTradeImportRequest, BrokerTradeImportRequestAdmin)
