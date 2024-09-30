import logging

from django.db import transaction
from django.utils.translation import gettext_lazy as _

from action_importers.ddn.appliers.capital_raise_applier import CapitalRaiseApplier
from action_importers.ddn.appliers.capital_raise_registration_applier import (
    CapitalRaiseRegistrationApplier,
)
from action_importers.ddn.appliers.dps_applier import DPSApplier
from action_importers.ddn.ddn_excel_importer import DDNExcelImporter
from action_importers.ddn.exceptions import DuplicateImportRequestError, DDNUnknownError
from action_importers.ddn.models import DDNImportRequest, DDNImportStatusChoices
from actions.models import BaseAction, ActorChoice
from notifications.models import PortfolioNotification

logger = logging.getLogger('django')


class DDNHandler:
    def __init__(self, ddn_import_request: DDNImportRequest):
        self.ddn_import_request = ddn_import_request
        self.importer = DDNExcelImporter(self.ddn_import_request)

    def _is_imported_before(self):
        return BaseAction.objects.filter(
            actor=ActorChoice.DDN_IMPORTER, tracing_number=self.ddn_import_request.uuid
        ).exists()

    def _export_exceptions(self):
        return '\n'.join(str(exception) for exception in self.importer.exceptions)

    def execute(self):
        if self._is_imported_before():
            self._notify_user_of_error()
            raise DuplicateImportRequestError(
                ddn_import_request=self.ddn_import_request
            )

        self._mark_request_as_processing()
        try:
            is_created = self._create_actions()

        except Exception as e:
            ddn_error = DDNUnknownError(_('Unknown error.'))
            self.ddn_import_request.status = DDNImportStatusChoices.FAIL
            self.ddn_import_request.error_message = str(ddn_error)
            self.ddn_import_request.save(update_fields=['status', 'error_message'])
            self._notify_user_of_error()
            raise ddn_error from e

        if is_created:
            self.ddn_import_request.status = DDNImportStatusChoices.SUCCESS
            self._notify_user_of_success()
        else:
            self.ddn_import_request.status = DDNImportStatusChoices.FAIL
            self.ddn_import_request.error_message = self._export_exceptions()
            self._notify_user_of_error()
        self.ddn_import_request.save(update_fields=['status', 'error_message'])

    def _mark_request_as_processing(self):
        self.ddn_import_request.status = DDNImportStatusChoices.PROCESSING
        self.ddn_import_request.save(update_fields=['status'])

    def _notify_user_of_success(self):
        PortfolioNotification.objects.create(
            portfolio=self.ddn_import_request.portfolio,
            message=_('DDN Excel File Processed successfully'),
        )

    def _create_actions(self):
        with transaction.atomic():
            trades_created = self.importer.create_all_trades()
            if not trades_created:
                return
            if self.ddn_import_request.apply_capital_raise:
                CapitalRaiseApplier(
                    ddn_import_request=self.ddn_import_request
                ).execute()
                CapitalRaiseRegistrationApplier(
                    ddn_import_request=self.ddn_import_request
                ).execute()
            if self.ddn_import_request.apply_dps:
                DPSApplier(ddn_import_request=self.ddn_import_request).execute()
        return trades_created

    def _notify_user_of_error(self):
        PortfolioNotification.objects.create(
            portfolio=self.ddn_import_request.portfolio,
            message=_('An Error Occurred While Processing DDN Excel File'),
        )
