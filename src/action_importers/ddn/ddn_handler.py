import logging
from action_importers.ddn.exceptions import DuplicateImportRequestError, DDNUnknownError
from action_importers.ddn.models import DDNImportRequest, DDNImportStatusChoices
from actions.models import BaseAction, ActorChoice
from action_importers.ddn.ddn_excel_importer import DDNExcelImporter
from django.utils.translation import gettext_lazy as _

logger = logging.getLogger('django')


class DDNHandler:
    def __init__(self, ddn_import_request: DDNImportRequest):
        self.ddn_import_request = ddn_import_request
        self.importer = DDNExcelImporter(self.ddn_import_request)

    def _is_imported_before(self):
        return BaseAction.objects.filter(
            actor=ActorChoice.DDN_IMPORTER, tracing_number=self.ddn_import_request.id
        ).exists()

    def _export_exceptions(self):
        return '\n'.join(str(exception) for exception in self.importer.exceptions)

    def create(self):
        if self._is_imported_before():
            raise DuplicateImportRequestError(
                ddn_import_request=self.ddn_import_request
            )

        self._mark_request_as_processing()
        try:
            created = self.importer.create_all_trades()
        except Exception as e:
            ddn_error = DDNUnknownError(_('Unknown error.'))
            logger.error(e)
            self.ddn_import_request.status = DDNImportStatusChoices.FAIL
            self.ddn_import_request.error_message = str(ddn_error)
            self.ddn_import_request.save(update_fields=['status', 'error_message'])
            raise ddn_error from e

        if created:
            self.ddn_import_request.status = DDNImportStatusChoices.SUCCESS
        else:
            self.ddn_import_request.status = DDNImportStatusChoices.FAIL
            self.ddn_import_request.error_message = self._export_exceptions()
        self.ddn_import_request.save(update_fields=['status', 'error_message'])

    def _mark_request_as_processing(self):
        self.ddn_import_request.status = DDNImportStatusChoices.PROCESSING
        self.ddn_import_request.save(update_fields=['status'])
