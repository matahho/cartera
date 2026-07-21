import logging
from django.db import transaction
from django.utils.translation import gettext_lazy as _

from action_importers.base_excel_importer import BaseExcelImporter
from action_importers.brokers_importers.models import BrokerTradeImportRequest
from action_importers.meeting_appliers.underwrite_applier import (
    UnderwriteConversionApplier,
)
from action_importers.ddn.excel_importer import DDNExcelImporter
from action_importers.exceptions import (
    DuplicateImportRequestError,
    ImporterUnknownError,
)
from action_importers.ddn.models import (
    DDNImportRequest,
    ImportStatusChoices,
)
from action_importers.brokers_importers.importers.sahra.excel_importer import (
    SahraTradeExcelImporter,
)
from actions.models import BaseAction, ActorChoice
from actions.underwrites.models import UnderwriteConversion
from actions.reapply_meetings import (
    reapply_capital_raise_and_capital_raise_registration_meetings,
    reapply_dps_meetings,
)
from brokers.models.broker import BrokerOMSChoice
from notifications.utils import create_notifications_for_all_users_of_portfolio

logger = logging.getLogger('django')


BROKERS_OMS_IMPORTER_MAPPING = {
    BrokerOMSChoice.SAHRA: SahraTradeExcelImporter,
}


class TradeImportHandler:
    def __init__(
        self, trade_import_request: DDNImportRequest | BrokerTradeImportRequest
    ):
        self.trade_import_request = trade_import_request
        self.importer = None

    def _get_importer(self) -> BaseExcelImporter:
        importer_class = None
        if isinstance(self.trade_import_request, BrokerTradeImportRequest):
            importer_class = BROKERS_OMS_IMPORTER_MAPPING.get(
                self.trade_import_request.broker.oms
            )
        if isinstance(self.trade_import_request, DDNImportRequest):
            importer_class = DDNExcelImporter

        return importer_class(self.trade_import_request)

    def _is_imported_before(self):
        return BaseAction.objects.filter(
            tracing_number=self.trade_import_request.uuid,
        ).exists()

    def _export_exceptions(self):
        assert self.importer is not None, 'Make sure to execute importer first'
        return '\n'.join(str(exception) for exception in self.importer.exceptions)

    def _export_warnings(self):
        assert self.importer is not None, 'Make sure to execute importer first'
        return '\n'.join(str(exception) for exception in self.importer.warnings)

    def execute(self):
        if self._is_imported_before():
            self._notify_user_of_error()
            raise DuplicateImportRequestError(import_request=self.trade_import_request)

        self._mark_request_as_processing()
        try:
            is_created = self._create_actions()

        except Exception as e:
            importer_error = ImporterUnknownError(_('Unknown error.'))
            self.trade_import_request.status = ImportStatusChoices.FAIL
            self.trade_import_request.error_message = (
                self._export_exceptions()
                if self.importer and self.importer.exceptions
                else str(importer_error)
            )
            self.trade_import_request.save(
                update_fields=['status', 'error_message', 'warning_message']
            )
            self._notify_user_of_error()
            logger.exception(f"Trade Import Error: {e}")
            raise importer_error from e

        if is_created:
            self.trade_import_request.status = ImportStatusChoices.SUCCESS
            self.trade_import_request.warning_message = self._export_warnings()
            self._notify_user_of_success()
        else:
            self.trade_import_request.status = ImportStatusChoices.FAIL
            self.trade_import_request.error_message = self._export_exceptions()
            self._notify_user_of_error()
        self.trade_import_request.save(
            update_fields=['status', 'error_message', 'warning_message']
        )

    def _mark_request_as_processing(self):
        self.trade_import_request.status = ImportStatusChoices.PROCESSING
        self.trade_import_request.save(update_fields=['status'])

    def _notify_user_of_success(self):
        create_notifications_for_all_users_of_portfolio(
            portfolio=self.trade_import_request.portfolio,
            content=_('Trade Excel File Processed successfully'),
        )

    def _get_securities_affected_by_meetings(self, created_actions):
        securities_list = list(
            set(
                [
                    created_action.get_affected_security()
                    for created_action in created_actions
                ]
            )
        )
        desired_underwrite_conversions = UnderwriteConversion.objects.filter(
            tracing_number=self.trade_import_request.uuid
        ).select_related('underlying_asset')
        for desired_underwrite_conversion in desired_underwrite_conversions:
            securities_list.append(desired_underwrite_conversion.underlying_asset)
        return securities_list

    def _create_actions(self):
        possible_actors = {
            DDNImportRequest: ActorChoice.DDN_IMPORTER,
            BrokerTradeImportRequest: ActorChoice.SAHRA_IMPORTER,
        }

        actor = possible_actors.get(self.trade_import_request.__class__)
        self.importer = self._get_importer()
        with transaction.atomic():
            created_trades = self.importer.create_all_actions()
            if not created_trades:
                return
            start_date = min(created_trades, key=lambda x: x.datetime).datetime.date()
            securities = list(set([trade.security for trade in created_trades]))
            UnderwriteConversionApplier(
                portfolio=self.trade_import_request.portfolio,
                securities=securities,
                tracing_number=self.trade_import_request.uuid,
                actor=actor,
            ).apply()

            securities_affected_by_meetings = self._get_securities_affected_by_meetings(
                created_trades
            )
            if self.trade_import_request.apply_capital_raise:
                reapply_capital_raise_and_capital_raise_registration_meetings(
                    portfolio=self.trade_import_request.portfolio,
                    securities=securities_affected_by_meetings,
                    start_date=start_date,
                    tracing_number=self.trade_import_request.uuid,
                    actor=actor,
                )
            if self.trade_import_request.apply_dps:
                reapply_dps_meetings(
                    portfolio=self.trade_import_request.portfolio,
                    securities=securities_affected_by_meetings,
                    start_date=start_date,
                    tracing_number=self.trade_import_request.uuid,
                    actor=actor,
                )

        return created_trades

    def _notify_user_of_error(self):
        create_notifications_for_all_users_of_portfolio(
            portfolio=self.trade_import_request.portfolio,
            content=_('An Error Occurred While Processing Trade Excel File'),
        )
