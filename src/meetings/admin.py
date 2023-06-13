from django.contrib.admin.decorators import register

from core.utils.jalali import jalali_date, jalali_datetime
from meetings.models import RaiseInCapitalDecision
from core.admin import CarteraAdmin


@register(RaiseInCapitalDecision)
class RaiseInCapitalDecisionAdmin(CarteraAdmin):
    list_display = [
        'security', 'jalali_decision_date', 'jalali_published_datetime', 'last_capital', 'raise_in_capital_amount'
    ]
    readonly_fields = ['created', 'modified']
    ordering = ['-decision_date', '-published_datetime']
    search_fields = ['security__symbol', 'last_capital']

    def raise_in_capital_amount(self, obj):
        return obj.raise_in_capital_amount

    def jalali_decision_date(self, obj):
        return jalali_date(obj.decision_date)

    def jalali_published_datetime(self, obj):
        return jalali_datetime(obj.published_datetime)
