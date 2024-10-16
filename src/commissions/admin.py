from django.contrib import admin
from jalali_date.templatetags.jalali_tags import to_jalali

from commissions.models import TradeCommission


@admin.register(TradeCommission)
class TradeCommissionAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'trade_type',
        'trade_market',
        'start_exercise_date',
        'security_type',
        'total_rate',
    ]
    list_filter = [
        'trade_type',
        'trade_market',
        'start_date',
        'security_type',
    ]

    def total_rate(self, obj):
        return round(obj.get_total_rate(), 8)

    def start_exercise_date(self, obj):
        return to_jalali(obj.start_date)
