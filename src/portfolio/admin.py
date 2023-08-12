from django.contrib.admin.decorators import register

from core.admin import CarteraAdmin

from portfolio.models import (
    Portfolio,
    PortfolioItem,
)


@register(Portfolio)
class PortfolioAdmin(CarteraAdmin):
    list_display = ['name', 'balance', 'units', 'user']
    ordering = ['-created']
    search_fields = ['name', 'user']


@register(PortfolioItem)
class PortfolioItemAdmin(CarteraAdmin):
    list_display = [
        'security',
        'volume',
        'untradeable_volume',
        'is_sold',
        'dividend',
        'is_dividend_paid',
    ]
    ordering = ['-created']
    search_fields = ['portfolio']
