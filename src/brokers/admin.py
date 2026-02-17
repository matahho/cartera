from django.contrib.admin import ModelAdmin
from django.contrib.admin.decorators import register
from brokers.models import Broker
from core.admin import market_admin_site


@register(Broker)
class BrokerAdmin(ModelAdmin):
    list_display = [
        'name',
        'csd_code',
        'modified',
        'created',
    ]
    search_fields = ['name', 'csd_code']


market_admin_site.register(Broker, BrokerAdmin)
