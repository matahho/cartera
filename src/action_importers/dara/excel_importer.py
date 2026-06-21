import datetime
import logging
from typing import Set

from action_importers.base_excel_importer import (
    BaseExcelImporter,
    _CSDSecurityResolver,
    DaraSecurityTypeChoices,
)
from action_importers.dara.exceptions import (
    DaraInvalidTotalPaidError,
    DaraInvalidSecurityDepositVolumeError,
)
from action_importers.dara.models import DaraImportRequest
from action_importers.exceptions import (
    ImporterRowSecurityError,
)
from actions.models import ActionTypeChoice
from actions.models import ActorChoice
from actions.security_deposits.models import SecurityDeposit
from actions.utils import get_default_time_of_action_type
from brokers.repository import BrokerRepository
from portfolios.preferences_utils import get_portfolio_preferences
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
        security_resolver: _CSDSecurityResolver,
        broker_name: str,
    ):
        self.security_resolver = security_resolver
        self.dara_import_request = dara_import_request
        self.security, self.dara_security_type = (
            self.security_resolver.get_security_by_symbol(security_symbol)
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

        self.broker = (
            BrokerRepository().get_by_name(broker_name=broker_name)
            or get_portfolio_preferences(
                portfolio=self.dara_import_request.portfolio,
                date=self.dara_import_request.apply_date,
            ).default_broker
        )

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
            broker=self.broker,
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

    def __init__(self, import_request):
        super().__init__(import_request)
        self.security_resolver = _CSDSecurityResolver()

    def _get_necessary_titles(self) -> Set[str]:
        return {
            'security_symbol',
            'security_deposit_volume',
            'total_paid',
            'asset_type',
            'broker_name',
        }

    def _get_half_space_normalized_titles(self) -> Set[str]:
        return {'broker_name'}

    def _create_row_instance(self, row, row_number):
        return _SecurityDepositRow(
            **row,
            dara_import_request=self.import_request,
            security_resolver=self.security_resolver,
        )

    def _should_skip_row(self, row: tuple[str]) -> bool:
        should_skip = super()._should_skip_row(row)
        is_sum_row = False
        for cell_value in row:
            if cell_value and 'جمع ارزش ریالی' in str(cell_value):
                is_sum_row = True
        return should_skip or is_sum_row
