from django.contrib.admin import ModelAdmin
from django.contrib.admin.decorators import register

from actions.withdrawals.models import Withdrawal


@register(Withdrawal)
class WithdrawalAdmin(ModelAdmin):
    list_display = (
        'datetime',
        'portfolio',
        'redeemed_units',
        'redemption_nav_per_unit',
    )
    ordering = ('-datetime',)
    search_fields = ('portfolio',)
