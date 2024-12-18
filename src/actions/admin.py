import random
import string
from django.contrib.admin import ModelAdmin
from import_export.admin import ImportMixin
from portfolios.models import Portfolio
from import_export.forms import ImportForm
from django import forms


class PortfolioForm(ImportForm):
    portfolio = forms.ModelChoiceField(queryset=Portfolio.objects.all(), required=True)


class AdminImportMixin(ImportMixin, ModelAdmin):
    import_form_class = PortfolioForm
    skip_import_confirm = True

    def get_import_data_kwargs(self, request, *args, **kwargs):
        form = kwargs.pop('form', None)
        if form and hasattr(form, 'cleaned_data'):
            portfolio = form.cleaned_data['portfolio']
            kwargs.update({'portfolio': portfolio})

        random_string = ''.join(random.choices(string.ascii_letters, k=12))
        kwargs.update({'tracing_number': 'admin_importer-' + random_string})

        return kwargs
