from django.core.exceptions import ValidationError
from django.utils.translation import gettext_lazy as _
from import_export import resources
from jdatetime import datetime as jdatetime
from actions.admin import AdminImportMixin
from actions.deposits.models import Deposit
from actions.models import ActionTypeChoice
from actions.models import ActorChoice
from actions.utils import get_default_time_of_action_type
from brokers.repository import BrokerRepository
from core.admin import (
    superuser_admin_site,
    pm_admin_site,
    PMAdminDefaultPermissionsMixin,
)


class DepositResource(resources.ModelResource):

    class Meta:
        model = Deposit
        fields = (
            'issued_units',
            'datetime',
            'issuance_nav_per_unit',
            'tracing_number',
            'portfolio',
            'broker_id',
        )
        import_id_fields = []

    def before_import(self, dataset, using_transactions=None, dry_run=False, **kwargs):
        dataset.headers = [
            (
                'datetime'
                if col == 'date'
                else 'issuance_nav_per_unit' if col == 'deposit' else col
            )
            for col in dataset.headers
        ]

    def before_import_row(self, row, **kwargs):
        jalali_datetime = row['datetime']

        gregorian_datetime = jdatetime.strptime(
            jalali_datetime, '%Y/%m/%d'
        ).togregorian()

        default_time = get_default_time_of_action_type(ActionTypeChoice.DEPOSIT)
        new_datetime = gregorian_datetime.replace(
            hour=default_time.hour,
            minute=default_time.minute,
            second=default_time.second,
        )

        row['datetime'] = new_datetime

    def after_init_instance(self, instance, new, row, **kwargs):
        instance.set_actor(ActorChoice.ADMIN_IMPORTER)

        instance.tracing_number = kwargs['tracing_number']
        instance.issued_units = 1

        portfolio = kwargs['portfolio']
        instance.portfolio = portfolio

        broker_repository = BrokerRepository()
        broker_id = row.get('broker_id')

        if broker_id is not None:
            broker = broker_repository.get_by_id(broker_id)
            if not broker:
                raise ValidationError(
                    _('Could not find proper broker with ID={broker_id}.').format(
                        broker_id=broker_id
                    )
                )
            instance.broker = broker


class DepositPMAdmin(PMAdminDefaultPermissionsMixin, AdminImportMixin):
    resource_class = DepositResource
    list_display = ('datetime', 'portfolio', 'issued_units', 'issuance_nav_per_unit')
    ordering = ('-datetime',)
    search_fields = ('portfolio',)

    def has_add_permission(self, request):
        return True


superuser_admin_site.register(Deposit, DepositPMAdmin)
pm_admin_site.register(Deposit, DepositPMAdmin)
