from django.contrib.admin.decorators import register

from core.admin import CarteraAdmin
from transactions.models import (
    Trade,
    Cash,
    InterestWage
)


@register(Trade)
class TradeAdmin(CarteraAdmin):
    list_display = ['security', 'price', 'volume', 'transaction_type']

    ordering = ['-created']
    search_fields = ['security__symbol']


@register(Cash)
class CashAdmin(CarteraAdmin):
    list_display = ['amount', 'nav', 'units', 'transaction_type']
    ordering = ['-created']
    search_fields = ['amount']


@register(InterestWage)
class InterestWageAdmin(CarteraAdmin):
    list_display = [
        'value', 'transaction_type'
    ]

    ordering = ['-created']
    search_fields = ['value']
