from django.contrib import admin

from actions.dps.models import DPS
from actions.api.description_visitor import DescriptionActionVisitor
from core.admin import market_admin_site


class DPSMarketAdmin(admin.ModelAdmin):
    readonly_fields = ['action_type']
    autocomplete_fields = ['security', 'portfolio']
    list_display = [
        'id',
        'datetime',
        'datetime',
        'portfolio',
        'description',
    ]

    def description(self, obj):
        return obj.accept(DescriptionActionVisitor())


market_admin_site.register(DPS, DPSMarketAdmin)
