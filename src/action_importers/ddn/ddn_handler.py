import logging
from django.db import transaction
from django.utils.translation import gettext_lazy as _
from action_importers.ddn.appliers.capital_raise_applier import CapitalRaiseApplier
from action_importers.ddn.appliers.capital_raise_registration_applier import (
    CapitalRaiseRegistrationApplier,
)
from action_importers.ddn.appliers.dps_applier import DPSApplier
from action_importers.ddn.appliers.underwrite_applier import UnderwriteConversionApplier
from action_importers.ddn.ddn_excel_importer import DDNExcelImporter
from action_importers.ddn.exceptions import DuplicateImportRequestError, DDNUnknownError
from action_importers.ddn.models import DDNImportRequest, DDNImportStatusChoices
from actions.models import BaseAction, ActorChoice
from actions.underwrites.models import UnderwriteConversion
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
            content=_('DDN Excel File Processed successfully'),
        )

    def _get_securities_affected_by_meetings(self, created_trades):
        securities_list = list(set([trade.security for trade in created_trades]))
        desired_underwrite_conversions = UnderwriteConversion.objects.filter(
            tracing_number=self.ddn_import_request.uuid
        ).select_related('underlying_asset')
        for desired_underwrite_conversion in desired_underwrite_conversions:
            securities_list.append(desired_underwrite_conversion.underlying_asset)
        return securities_list

    def _create_actions(self):
        with transaction.atomic():
            created_trades = self.importer.create_all_trades()
            if not created_trades:
                return
            start_date = min(created_trades, key=lambda x: x.datetime).datetime.date()
            securities = list(set([trade.security for trade in created_trades]))
            UnderwriteConversionApplier(
                portfolio=self.ddn_import_request.portfolio,
                securities=securities,
                tracing_number=self.ddn_import_request.uuid,
                actor=ActorChoice.DDN_IMPORTER,
            ).apply()

            securities_affected_by_meetings = self._get_securities_affected_by_meetings(
                created_trades
            )

            if self.ddn_import_request.apply_capital_raise:
                CapitalRaiseApplier(
                    portfolio=self.ddn_import_request.portfolio,
                    securities=securities_affected_by_meetings,
                    start_date=start_date,
                    tracing_number=self.ddn_import_request.uuid,
                    actor=ActorChoice.DDN_IMPORTER,
                ).apply()
                CapitalRaiseRegistrationApplier(
                    portfolio=self.ddn_import_request.portfolio,
                    securities=securities_affected_by_meetings,
                    start_date=start_date,
                    tracing_number=self.ddn_import_request.uuid,
                    actor=ActorChoice.DDN_IMPORTER,
                ).apply()
            if self.ddn_import_request.apply_dps:
                DPSApplier(
                    portfolio=self.ddn_import_request.portfolio,
                    securities=securities_affected_by_meetings,
                    start_date=start_date,
                    tracing_number=self.ddn_import_request.uuid,
                    actor=ActorChoice.DDN_IMPORTER,
                ).apply()
        return created_trades

    def _notify_user_of_error(self):
        PortfolioNotification.objects.create(
            portfolio=self.ddn_import_request.portfolio,
            content=_('An Error Occurred While Processing DDN Excel File'),
        )
