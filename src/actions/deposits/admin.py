from django.contrib.admin import ModelAdmin
from django.contrib.admin.decorators import register

from actions.deposits.models import Deposit


@register(Deposit)
class DepositAdmin(ModelAdmin):
    list_display = ('datetime', 'portfolio', 'issued_units', 'issuance_nav_per_unit')
    ordering = ('-datetime',)
    search_fields = ('portfolio',)
