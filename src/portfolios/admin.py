from django.contrib.admin import ModelAdmin
from django.contrib.admin.decorators import register

from core.admin import market_admin_site
from portfolios.models import (
    Portfolio,
)
from portfolios.models.portfolio import PortfolioAccess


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


@register(PortfolioAccess)
class PortfolioAccessAdmin(ModelAdmin):
    list_display = [
        'portfolio_name',
        'user_enigma_id',
        'has_edit_access',
        'has_view_access',
    ]
    search_fields = ['portfolio__name', 'user__enigma_id']
    autocomplete_fields = ['portfolio', 'user']

    def portfolio_name(self, obj):
        return obj.portfolio.name

    def user_enigma_id(self, obj):
        return obj.user.enigma_id


market_admin_site.register(Portfolio, PortfolioMarketAdmin)
