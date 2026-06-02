from django.contrib.admin import ModelAdmin

from brokers.models import Broker
from core.admin import (
    pm_admin_site,
    superuser_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class BrokerAdmin(PMAdminDefaultPermissionsMixin, ModelAdmin):
    list_display = [
        'name',
        'proposed_name',
        'csd_code',
        'modified',
        'created',
    ]
    search_fields = ['name', 'proposed_name', 'csd_code']


pm_admin_site.register(Broker, BrokerAdmin)
superuser_admin_site.register(Broker, BrokerAdmin)
