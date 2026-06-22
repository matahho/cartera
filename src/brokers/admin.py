from django.contrib.admin import ModelAdmin

from brokers.models import Broker
from core.admin import (
    pm_admin_site,
    superuser_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class BrokerPMAdmin(PMAdminDefaultPermissionsMixin, ModelAdmin):
    list_display = [
        'name',
        'proposed_name',
        'csd_code',
        'modified',
        'created',
    ]
    search_fields = ['name', 'proposed_name', 'csd_code']
    readonly_fields = ['modified', 'created', 'csd_code', 'proposed_name']

    def has_change_permission(self, request, obj=...):
        return True


pm_admin_site.register(Broker, BrokerPMAdmin)
superuser_admin_site.register(Broker, BrokerPMAdmin)
