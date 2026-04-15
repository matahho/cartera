import decimal

from django import forms
from django.contrib import admin
from jalali_date.templatetags.jalali_tags import to_jalali

from commissions.models import TradeCommission
from core.admin import superuser_admin_site


class CustomDecimalWidget(forms.widgets.NumberInput):
    def render(self, name, value, attrs=None, renderer=None):
        if value is not None and isinstance(value, decimal.Decimal):
            value = value.normalize()
        return super().render(name, value, attrs, renderer)


class ThousandSeparatedNumber(forms.widgets.TextInput):
    def render(self, name, value, attrs=None, renderer=None):
        value = value and f'{int(value):,}'
        return super().render(name, value, attrs, renderer)


class ThousandSeparatedIntegerField(forms.CharField):
    def clean(self, value):
        value = super().clean(value).replace(',', '')
        return value and int(value)


class CommissionAdminForm(forms.ModelForm):
    brokers_rate = forms.DecimalField(widget=CustomDecimalWidget)
    brokers_cap = ThousandSeparatedIntegerField(widget=ThousandSeparatedNumber)

    bourse_retail_trades_rate = forms.DecimalField(widget=CustomDecimalWidget)
    bourse_retail_trades_cap = ThousandSeparatedIntegerField(
        widget=ThousandSeparatedNumber()
    )

    central_depository_rate = forms.DecimalField(widget=CustomDecimalWidget)
    central_depository_cap = ThousandSeparatedIntegerField(
        widget=ThousandSeparatedNumber()
    )

    IT_management_rate = forms.DecimalField(widget=CustomDecimalWidget)
    IT_management_cap = ThousandSeparatedIntegerField(widget=ThousandSeparatedNumber())

    bourse_supervision_rate = forms.DecimalField(widget=CustomDecimalWidget)
    bourse_supervision_cap = ThousandSeparatedIntegerField(
        widget=ThousandSeparatedNumber()
    )

    tax_rate = forms.DecimalField(widget=CustomDecimalWidget)


class TradeCommissionAdmin(admin.ModelAdmin):
    list_display = [
        'id',
        'trade_type',
        'trade_market',
        'start_exercise_date',
        'asset_type',
        'total_rate',
    ]
    list_filter = [
        'trade_type',
        'trade_market',
        'start_date',
        'asset_type',
    ]
    form = CommissionAdminForm

    def total_rate(self, obj):
        return obj.get_total_rate()

    def start_exercise_date(self, obj):
        return to_jalali(obj.start_date)


superuser_admin_site.register(TradeCommission, TradeCommissionAdmin)
