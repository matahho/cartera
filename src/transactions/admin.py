from django.contrib.admin.decorators import register

from core.admin import CarteraAdmin
from transactions.models import Trade, Cash


@register(Trade)
class TradeAdmin(CarteraAdmin):
    list_display = [
        'security', 'price', 'volume'
    ]

    ordering = ['-created']
    search_fields = ['security__symbol']


@register(Cash)
class CashAdmin(CarteraAdmin):
    list_display = [
        'amount', 'nav', 'unit'
    ]

    ordering = ['-created']
    search_fields = ['amount']
