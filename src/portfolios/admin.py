from django.contrib import admin

from core.admin import market_admin_site, superuser_admin_site
from portfolios.models import (
    Portfolio,
)
from portfolios.models.portfolio import PortfolioAccess


class PortfolioAccessInline(admin.TabularInline):
    model = PortfolioAccess
    extra = 1
    autocomplete_fields = ['user']


class PortfolioAdmin(admin.ModelAdmin):
    list_display = ['name', 'portfolio_manager']
    fields = [
        'name',
        'status',
        'bourse_code',
        'uuid',
        'portfolio_manager',
    ]
    readonly_fields = ['uuid']
    ordering = ['-created']
    search_fields = ['name']
    autocomplete_fields = ['portfolio_manager']
    inlines = [PortfolioAccessInline]

    def get_readonly_fields(self, request, obj=None):
        if obj is not None:
            return ['uuid', 'portfolio_manager']
        return ['uuid']

    def save_model(self, request, obj, form, change):
        from django.db import transaction

        with transaction.atomic():
            super().save_model(request, obj, form, change)
            if not change:
                PortfolioAccess.objects.create(
                    user=obj.portfolio_manager,
                    portfolio=obj,
                    has_edit_access=True,
                    has_view_access=True,
                )


class PortfolioMarketAdmin(admin.ModelAdmin):
    list_display = ['name', 'portfolio_manager']
    ordering = ['-created']
    search_fields = ['name', 'portfolio_manager']

    def has_change_permission(self, request, obj=None):
        return False

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class PortfolioAccessAdmin(admin.ModelAdmin):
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


superuser_admin_site.register(Portfolio, PortfolioAdmin)
superuser_admin_site.register(PortfolioAccess, PortfolioAccessAdmin)
market_admin_site.register(Portfolio, PortfolioMarketAdmin)
