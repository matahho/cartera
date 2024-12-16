import random
import string
from django.contrib.admin import ModelAdmin
from django.contrib.admin.decorators import register
from actions.deposits.models import Deposit
from import_export.admin import ImportMixin
from import_export import resources
from actions.models import ActorChoice
from jdatetime import datetime as jdatetime
from portfolios.models import Portfolio
from import_export.forms import ImportForm
from django import forms


class DepositImportForm(ImportForm):
    portfolio = forms.ModelChoiceField(queryset=Portfolio.objects.all(), required=True)


class DepositResource(resources.ModelResource):
    class Meta:
        model = Deposit
        fields = (
            'issued_units',
            'datetime',
            'issuance_nav_per_unit',
            'tracing_number',
            'portfolio',
        )
        import_id_fields = []

    def before_import(self, dataset, using_transactions=None, dry_run=False, **kwargs):
        dataset.headers = [
            'datetime'
            if col == 'date'
            else 'issuance_nav_per_unit'
            if col == 'deposit'
            else col
            for col in dataset.headers
        ]

    def before_import_row(self, row, **kwargs):
        jalali_datetime = row['datetime']

        gregorian_datetime = jdatetime.strptime(
            jalali_datetime, '%Y/%m/%d'
        ).togregorian()

        new_datetime = gregorian_datetime.replace(hour=7, minute=0, second=0)

        row['datetime'] = new_datetime

    def after_init_instance(self, instance, new, row, **kwargs):
        instance.set_actor(ActorChoice.ADMIN_IMPORTER)

        instance.tracing_number = kwargs['tracing_number']

        instance.issued_units = 1

        portfolio = kwargs['portfolio']
        instance.portfolio = portfolio


@register(Deposit)
class DepositAdmin(ImportMixin, ModelAdmin):
    resource_class = DepositResource
    list_display = ('datetime', 'portfolio', 'issued_units', 'issuance_nav_per_unit')
    ordering = ('-datetime',)
    search_fields = ('portfolio',)

    import_form_class = DepositImportForm
    skip_import_confirm = True

    def get_import_data_kwargs(self, request, *args, **kwargs):
        form = kwargs.pop('form', None)
        if form and hasattr(form, 'cleaned_data'):
            portfolio = form.cleaned_data['portfolio']
            kwargs.update({'portfolio': portfolio})

        random_string = ''.join(random.choices(string.ascii_letters, k=12))
        kwargs.update({'tracing_number': 'admin_importer-' + random_string})

        return kwargs
