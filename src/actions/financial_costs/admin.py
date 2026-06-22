from import_export import resources
from jdatetime import datetime as jdatetime

from actions.admin import AdminImportMixin
from actions.financial_costs.models import FinancialCost
from actions.models import ActorChoice
from core.admin import (
    superuser_admin_site,
    pm_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class FinancialCostResource(resources.ModelResource):
    class Meta:
        model = FinancialCost
        fields = (
            'amount',
            'datetime',
            'tracing_number',
            'portfolio',
        )
        import_id_fields = []

    def before_import(self, dataset, using_transactions=None, dry_run=False, **kwargs):
        dataset.headers = [
            'datetime' if col == 'date' else 'amount' if col == 'cost' else col
            for col in dataset.headers
        ]

    def before_import_row(self, row, **kwargs):
        jalali_datetime = row['datetime']
        gregorian_datetime = jdatetime.strptime(
            jalali_datetime, '%Y/%m/%d'
        ).togregorian()
        new_datetime = gregorian_datetime.replace(hour=17, minute=0, second=0)
        row['datetime'] = new_datetime

    def after_init_instance(self, instance, new, row, **kwargs):
        instance.set_actor(ActorChoice.ADMIN_IMPORTER)
        instance.tracing_number = kwargs['tracing_number']
        portfolio = kwargs['portfolio']
        instance.portfolio = portfolio


class FinancialCostPMAdmin(PMAdminDefaultPermissionsMixin, AdminImportMixin):
    resource_class = FinancialCostResource
    list_display = ('datetime', 'portfolio', 'amount')
    ordering = ('-datetime',)
    search_fields = ('portfolio',)

    def has_add_permission(self, request):
        return True


superuser_admin_site.register(FinancialCost, FinancialCostPMAdmin)
pm_admin_site.register(FinancialCost, FinancialCostPMAdmin)
