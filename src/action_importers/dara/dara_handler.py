import logging

from django.db import transaction
from django.utils.translation import gettext_lazy as _

from action_importers.dara.excel_importer import DaraExcelImporter
from action_importers.dara.models import DaraImportRequest, ImportStatusChoices
from action_importers.exceptions import (
    DuplicateImportRequestError,
    ImporterUnknownError,
)
from actions.models import BaseAction, ActorChoice
from actions.reapply_meetings import (
    reapply_capital_raise_and_capital_raise_registration_meetings,
    reapply_dps_meetings,
)
from notifications.utils import create_notifications_for_all_users_of_portfolio

logger = logging.getLogger('django')


class DaraHandler:
    def __init__(self, dara_import_request: DaraImportRequest):
        self.dara_import_request = dara_import_request
        self.importer = DaraExcelImporter(self.dara_import_request)

    def _is_imported_before(self):
        return BaseAction.objects.filter(
            actor=ActorChoice.DARA_IMPORTER,
            tracing_number=self.dara_import_request.uuid,
        ).exists()

    def _export_exceptions(self):
        return '\n'.join(str(exception) for exception in self.importer.exceptions)

    def execute(self):
        if self._is_imported_before():
            self._notify_user_of_error()
            raise DuplicateImportRequestError(import_request=self.dara_import_request)

        self._mark_request_as_processing()
        try:
            is_created = self._create_actions()

        except Exception as e:
            dara_error = ImporterUnknownError(_('Unknown error.'))
            self.dara_import_request.status = ImportStatusChoices.FAIL
            self.dara_import_request.error_message = (
                self._export_exceptions()
                if self.importer and self.importer.exceptions
                else str(dara_error)
            )
            self.dara_import_request.save(update_fields=['status', 'error_message'])
            self._notify_user_of_error()
            raise dara_error from e

        if is_created:
            self.dara_import_request.status = ImportStatusChoices.SUCCESS
            self._notify_user_of_success()
        else:
            self.dara_import_request.status = ImportStatusChoices.FAIL
            self.dara_import_request.error_message = self._export_exceptions()
            self._notify_user_of_error()
        self.dara_import_request.save(update_fields=['status', 'error_message'])

    def _mark_request_as_processing(self):
        self.dara_import_request.status = ImportStatusChoices.PROCESSING
        self.dara_import_request.save(update_fields=['status'])

    def _notify_user_of_success(self):
        create_notifications_for_all_users_of_portfolio(
            portfolio=self.dara_import_request.portfolio,
            content=_('Dara Excel File Processed successfully'),
        )

    def _create_actions(self):
        with transaction.atomic():
            created_deposits = self.importer.create_all_actions()
            if not created_deposits:
                return

            start_date = min(created_deposits, key=lambda x: x.datetime).datetime.date()
            securities_affected_by_meetings = list(
                set([deposit.security for deposit in created_deposits])
            )

            reapply_capital_raise_and_capital_raise_registration_meetings(
                portfolio=self.dara_import_request.portfolio,
                securities=securities_affected_by_meetings,
                start_date=start_date,
                tracing_number=self.dara_import_request.uuid,
                actor=ActorChoice.DARA_IMPORTER,
            )

            reapply_dps_meetings(
                portfolio=self.dara_import_request.portfolio,
                securities=securities_affected_by_meetings,
                start_date=start_date,
                tracing_number=self.dara_import_request.uuid,
                actor=ActorChoice.DARA_IMPORTER,
            )
        return created_deposits

    def _notify_user_of_error(self):
        create_notifications_for_all_users_of_portfolio(
            portfolio=self.dara_import_request.portfolio,
            content=_('An Error Occurred While Processing Dara Excel File'),
        )
