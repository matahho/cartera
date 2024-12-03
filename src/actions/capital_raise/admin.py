from django.contrib import admin

from actions.api.description_visitor import DescriptionActionVisitor
from actions.capital_raise.models import CapitalRaise
from core.admin import market_admin_site


class CapitalRaiseMarketAdmin(admin.ModelAdmin):
    readonly_fields = ['action_type']
    autocomplete_fields = ['security', 'stock_right_security', 'portfolio']
    list_display = [
        'id',
        'security',
        'stock_right_security',
        'datetime',
        'portfolio',
        'description',
    ]

    def description(self, obj):
        return obj.accept(DescriptionActionVisitor())


market_admin_site.register(CapitalRaise, CapitalRaiseMarketAdmin)
