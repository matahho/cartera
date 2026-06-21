import datetime
import logging
from typing import Set
from django.db import IntegrityError
from jdatetime import datetime as jdatetime
from psycopg2 import errors

from action_importers.base_excel_importer import BaseExcelImporter, _CSDSecurityResolver

from action_importers.ddn.action_creation_strategy import (
    OptionSettlementCreationStrategy,
    DDNBuyCreationStrategy,
    DDNSaleCreationStrategy,
)
from action_importers.ddn.action_creation_strategy.ddn_option_settlement_creation_strategy import (
    OPTION_SETTLEMENT_CHARACTER_PARAMS,
)

from action_importers.ddn.exceptions import (
    DDNRowDuplicationError,
    DDNRowTradeTypeError,
)
from action_importers.ddn.models import DDNImportRequest
from action_importers.exceptions import (
    ImporterRowDateStrError,
    ImporterRowSecurityError,
    ImporterRowErrorWrapper,
)
from actions.models import ActorChoice
from commissions.cashbacks.repository import CashbackRepository
from brokers.models import Broker
from brokers.repository import BrokerRepository
from portfolios.preferences_utils import get_portfolio_preferences
from django.utils import timezone

logger = logging.getLogger('django')


class _ActionRow:
    DDN_DATE_STR_FORMAT = '%Y/%m/%d'

    def __init__(
        self,
        security_symbol: str,
        security_symbol_12chars: str,
        date_str: str,
        buy_volume: int,
        sale_volume: int,
        buy_average_price: int,
        sale_average_price: int,
        broker_name: str,
        broker_csd_code: str,
        csd_transaction_id: str,
        ddn_import_request: DDNImportRequest,
    ):

        self.buy_volume = buy_volume
        self.buy_average_price = buy_average_price
        self.sale_volume = sale_volume
        self.sale_average_price = sale_average_price
        self.ddn_import_request = ddn_import_request
        self.security_symbol = security_symbol
        security_resolver = _CSDSecurityResolver()

        self.security, _ = security_resolver.get_security_by_symbol_12chars(
            security_symbol_12chars
        )
        if not self.security:
            self.security, _ = security_resolver.get_security_by_symbol(security_symbol)
        if not self.security:
            raise ImporterRowSecurityError(security_symbol, security_symbol_12chars)

        self.date = self._parse_date(date_str=date_str)

        self.broker = self._get_or_create_broker(
            broker_csd_code=broker_csd_code,
            broker_name=broker_name,
            target_date=self.date,
        )

        self.csd_transaction_id = csd_transaction_id
        self.action_creation_strategy = self._get_action_creation_strategy()

    def _parse_date(self, date_str: str) -> datetime.date:
        try:
            return (
                jdatetime.strptime(date_str, self.DDN_DATE_STR_FORMAT)
                .togregorian()
                .date()
            )
        except (ValueError, TypeError):
            raise ImporterRowDateStrError()

    def _get_action_creation_strategy(self):
        if self._has_option_settlement_character():
            return OptionSettlementCreationStrategy(self)

        is_buy = self.buy_volume and self.buy_average_price
        is_sale = self.sale_volume and self.sale_average_price
        if is_buy and not is_sale:
            return DDNBuyCreationStrategy(self)
        if is_sale and not is_buy:
            return DDNSaleCreationStrategy(self)

        raise DDNRowTradeTypeError()

    def _has_option_settlement_character(self):
        if not self.security_symbol:
            return False
        return any(
            option_settlement_special_char in self.security_symbol
            for option_settlement_special_char in OPTION_SETTLEMENT_CHARACTER_PARAMS.keys()
        )

    def _get_or_create_broker(
        self,
        broker_csd_code: str,
        broker_name: str | None = None,
        target_date=timezone.now().date(),
    ) -> Broker:
        if not broker_csd_code and not broker_name:

            return get_portfolio_preferences(
                portfolio=self.ddn_import_request.portfolio, date=target_date
            ).default_broker

        broker_repository = BrokerRepository()

        founded_broker = broker_repository.get_by_csd_code(
            broker_csd_code
        ) or broker_repository.get_by_name(broker_name)

        if not founded_broker:
            founded_broker = Broker.objects.create(
                csd_code=broker_csd_code,
                proposed_name=broker_name,
            )
            BrokerRepository.invalidate_instance()

        return founded_broker

    def create_corresponding_action_in_memory(self):
        action_class = self.action_creation_strategy.action_class
        in_memory_action = action_class(
            **self.action_creation_strategy.get_action_fields_kwargs()
        )
        in_memory_action.set_actor(ActorChoice.DDN_IMPORTER)
        return in_memory_action


class DDNExcelImporter(BaseExcelImporter):
    columns_info = {
        'row_number': {'title': 'ردیف', 'type': int},
        'bourse_code': {'title': 'کد بورسی', 'type': str},
        'shasa_code': {'title': 'کد شسا', 'type': str},
        'security_symbol': {'title': 'نماد', 'type': str},
        'security_symbol_12chars': {'title': 'آیزین شرکت', 'type': str},
        'date_str': {'title': 'تاریخ معامله', 'type': str},
        'buy_volume': {'title': 'تعداد سهام(خرید)', 'type': int},
        'sale_volume': {'title': 'تعداد سهام (فروش)', 'type': int},
        'buy_average_price': {'title': 'میانگین قیمت خرید (ریال)', 'type': int},
        'sale_average_price': {'title': 'میانگین قیمت فروش (ریال)', 'type': int},
        'broker_name': {'title': 'کارگزار ناظر', 'type': str},
        'broker_csd_code': {'title': 'کد کارگزار ناظر', 'type': str},
        'csd_transaction_id': {'title': 'شماره اعلامیه', 'type': str},
    }

    def __init__(self, import_request):
        super().__init__(import_request)
        CashbackRepository.invalidate_instance()

    def _get_necessary_titles(self) -> Set[str]:
        return {
            'security_symbol',
            'security_symbol_12chars',
            'date_str',
            'buy_volume',
            'sale_volume',
            'buy_average_price',
            'sale_average_price',
            'broker_name',
            'broker_csd_code',
            'csd_transaction_id',
        }

    def _get_half_space_normalized_titles(self) -> Set[str]:
        return {'broker_name'}

    def _create_row_instance(self, row, row_number):
        return _ActionRow(
            **row,
            ddn_import_request=self.import_request,
        )

    def _save_in_memory_row_action(self, action, row_number):
        try:
            return super()._save_in_memory_row_action(action, row_number)
        except IntegrityError as e:
            if isinstance(e.__cause__, errors.UniqueViolation):
                warning = DDNRowDuplicationError(
                    csd_transaction_id=action.csd_transaction_id,
                )

                self.warnings.append(
                    ImporterRowErrorWrapper(
                        importer_exception=warning, row_number=row_number
                    )
                )
                return None
            else:
                raise e
