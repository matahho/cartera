from django.contrib.admin import ModelAdmin
from django.contrib.admin.decorators import register

from core.admin import market_admin_site
from portfolios.models import (
    Portfolio,
)


@register(Portfolio)
class PortfolioAdmin(ModelAdmin):
    list_display = ['name', 'portfolio_manager']
    ordering = ['-created']
    search_fields = ['name', 'portfolio_manager']


class PortfolioMarketAdmin(ModelAdmin):
    list_display = ['name', 'portfolio_manager']
    ordering = ['-created']
    search_fields = ['name', 'portfolio_manager']

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


market_admin_site.register(Portfolio, PortfolioMarketAdmin)
