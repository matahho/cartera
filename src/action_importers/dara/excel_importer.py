import datetime
import logging
from typing import List, Set
from django.db import transaction
from action_importers.dara.models import DaraImportRequest
from action_importers.base_excel_importer import (
    BaseExcelImporter,
    _CSDSecurityResolver,
    DaraSecurityTypeChoices,
    _BrokerCache,
)
from action_importers.exceptions import (
    ImporterRowErrorWrapper,
    ImporterRowError,
    ImporterRowSecurityError,
)
from action_importers.dara.exceptions import (
    DaraInvalidTotalPaidError,
    DaraInvalidSecurityDepositVolumeError,
)
from actions.security_deposits.models import SecurityDeposit
from actions.models import ActorChoice
from actions.utils import get_default_time_of_action_type
from actions.models import ActionTypeChoice
from securities.price_v2 import Price


logger = logging.getLogger('django')


class CSDAssetType:
    OPTION_WRITE = 'فروش اختیار'
    NORMAL = 'عادی'


class _SecurityDepositRow:
    def __init__(
        self,
        security_symbol: str,
        security_deposit_volume: int,
        total_paid: int,
        asset_type: str,
        dara_import_request: DaraImportRequest,
        security_cache: _CSDSecurityResolver,
    ):
        self.security_cache = security_cache
        self.dara_import_request = dara_import_request
        self.security, self.dara_security_type = self.security_cache.get_security(
            security_symbol
        )
        self.action_class = SecurityDeposit
        self.asset_type = asset_type

        if not self.security:
            raise ImporterRowSecurityError(security_symbol)
        if total_paid is not None and total_paid >= 0:
            if total_paid == 0:
                yesterday_date = (
                    self.dara_import_request.apply_date - datetime.timedelta(days=1)
                )
                price_per_share = Price().get_price_of_security_for_a_date(
                    security_enigma_id=self.security.enigma_id, date=yesterday_date
                )
                self.total_paid = price_per_share * security_deposit_volume
            else:
                self.total_paid = total_paid

        else:
            raise DaraInvalidTotalPaidError()

        if security_deposit_volume and security_deposit_volume > 0:
            self.volume = security_deposit_volume

            if self.asset_type == CSDAssetType.OPTION_WRITE:
                self.volume *= -1
        else:
            raise DaraInvalidSecurityDepositVolumeError()

        self.deposited_security_price = total_paid / security_deposit_volume

    def create_corresponding_action_in_memory(self):
        action_type = ActionTypeChoice.SECURITY_DEPOSIT

        security_deposit_action = self.action_class(
            security=self.security,
            total_paid_amount=self.total_paid,
            deposit_volume=self.volume,
            deposit_price=self.deposited_security_price,
            issuance_nav_per_unit=self.dara_import_request.issuance_nav_per_unit,
            datetime=datetime.datetime.combine(
                date=self.dara_import_request.apply_date,
                time=(get_default_time_of_action_type(action_type)),
            ),
            portfolio=self.dara_import_request.portfolio,
            tracing_number=self.dara_import_request.uuid,
            is_tradable=self.dara_security_type != DaraSecurityTypeChoices.BONUS_SHARE,
        )
        security_deposit_action.set_actor(ActorChoice.DARA_IMPORTER)
        return security_deposit_action


class DaraExcelImporter(BaseExcelImporter):
    columns_info = {
        'row_number': {'title': 'ردیف', 'type': int},
        'share_holder_code': {'title': 'کد سهامداری', 'type': str},
        'security_symbol': {'title': 'نماد', 'type': str},
        'company_name': {'title': 'نام شرکت', 'type': str},
        'security_deposit_volume': {'title': 'تعداد سهم', 'type': int},
        'tradeable_volume': {'title': 'میزان دارایی قابل معامله', 'type': int},
        'total_paid': {'title': 'ارزش ریالی', 'type': int},
        'percentage': {'title': 'درصد از کل', 'type': float},
        'asset_type': {'title': 'نوع دارایی', 'type': str},
        'broker_name': {'title': 'کارگزار ناظر', 'type': str},
        'status': {'title': 'وضعیت', 'type': str},
    }

    def _get_necessary_titles(self) -> Set[str]:
        return {
            'security_symbol',
            'security_deposit_volume',
            'total_paid',
            'asset_type',
        }

    def _prepare_broker_cache(self):
        portfolio = self.import_request.portfolio
        self.broker_cache = _BrokerCache(portfolio=portfolio)

    def _prepare_security_resolver(self):
        if self.security_cache:
            return
        json_records = self._convert_file_to_json()
        symbols = set(
            record.get('security_symbol')
            for record in json_records
            if record.get('security_symbol')
        )
        self.security_cache = _CSDSecurityResolver(
            symbols=symbols, symbol_12chars=set()
        )

    def create_all_actions(self) -> List[SecurityDeposit]:
        json_records = self._convert_file_to_json()
        row_counter = 1
        security_deposit_rows = []
        for row in json_records:
            try:
                security_deposit_row = _SecurityDepositRow(
                    **row,
                    dara_import_request=self.import_request,
                    security_cache=self.security_cache,
                )
                security_deposit_rows.append(security_deposit_row)
            except ImporterRowError as e:
                self.exceptions.append(
                    ImporterRowErrorWrapper(
                        importer_exception=e, row_number=row_counter
                    )
                )
            row_counter += 1

        if self.exceptions:
            return []
        security_deposits = [
            security_deposit_row.create_corresponding_action_in_memory()
            for security_deposit_row in security_deposit_rows
        ]
        with transaction.atomic():
            for security_deposit in security_deposits:
                security_deposit.save()
        return security_deposits

    def _should_skip_row(self, row: tuple[str]) -> bool:
        should_skip = super()._should_skip_row(row)
        is_sum_row = False
        for cell_value in row:
            if cell_value and 'جمع ارزش ریالی' in str(cell_value):
                is_sum_row = True
        return should_skip or is_sum_row
