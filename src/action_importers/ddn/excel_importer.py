import datetime
import logging
from typing import Type, Set, List

import math
from django.db import IntegrityError
from jdatetime import datetime as jdatetime
from psycopg2 import errors

from action_importers.base_excel_importer import (
    BaseExcelImporter,
    _CSDSecurityResolver,
    _BrokerCache,
)
from action_importers.ddn.exceptions import (
    DDNRowDuplicationError,
)
from action_importers.ddn.exceptions import (
    DDNRowTradeTypeError,
)
from action_importers.ddn.models import DDNImportRequest
from action_importers.exceptions import (
    ImporterRowDateStrError,
    ImporterRowSecurityError,
)
from action_importers.exceptions import (
    ImporterRowErrorWrapper,
)
from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.models import ActorChoice
from actions.sales.models import Sale
from actions.utils import get_default_time_of_action_type
from commissions.commission_calculator import CommissionCalculatorWithCache
from commissions.cashbacks.models import Cashback
from securities.models.security import OPTION_TYPES

logger = logging.getLogger('django')


class _TradeRow:
    DDN_DATE_STR_FORMAT = '%Y/%m/%d'
    Action_type_mapping = {Buy: ActionTypeChoice.BUY, Sale: ActionTypeChoice.SALE}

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
        security_resolver: _CSDSecurityResolver,
        broker_cache: _BrokerCache,
        cashbacks: List[Cashback],
    ):
        self.commission_calculator = CommissionCalculatorWithCache()
        self.volume = None
        self.price = None
        self.gross_value = None
        self.security_resolver = security_resolver
        self.broker_cache = broker_cache
        self.ddn_import_request = ddn_import_request
        self.security, _ = self.security_resolver.get_security(security_symbol_12chars)
        if not self.security:
            self.security, _ = self.security_resolver.get_security(security_symbol)
        if not self.security:
            raise ImporterRowSecurityError(security_symbol, security_symbol_12chars)

        self.broker = self.broker_cache.get_or_create_broker(
            broker_csd_code=broker_csd_code,
            broker_name=broker_name,
        )
        self.cashbacks = cashbacks

        self.date = self._parse_date(date_str=date_str)
        (
            self.action_class,
            self.price,
            self.volume,
        ) = self._get_action_class_price_volume(
            buy_volume, sale_volume, buy_average_price, sale_average_price
        )
        if self.security.security_type in OPTION_TYPES:
            self.gross_value = (
                self.price * self.volume * self.security.option_detail.contract_size
            )
        else:
            self.gross_value = self.price * self.volume

        self.csd_transaction_id = csd_transaction_id

    def _parse_date(self, date_str: str) -> datetime.date:
        try:
            return (
                jdatetime.strptime(date_str, self.DDN_DATE_STR_FORMAT)
                .togregorian()
                .date()
            )
        except (ValueError, TypeError):
            raise ImporterRowDateStrError()

    def _get_action_class_price_volume(
        self,
        buy_volume: int,
        sale_volume: int,
        buy_average_price: int,
        sale_average_price: int,
    ) -> tuple[Type[Buy | Sale], int, int]:
        if buy_volume and buy_average_price:
            return Buy, buy_average_price, buy_volume
        elif sale_volume and sale_average_price:
            return Sale, sale_average_price, sale_volume
        else:
            raise DDNRowTradeTypeError()

    def _get_cashback_rate(self):
        for cashback in self.cashbacks:
            if (
                cashback.broker_id == self.broker.id
                and cashback.start_date <= self.date <= cashback.end_date
            ):
                return cashback.cashback_rate
        return 0

    def create_corresponding_action_in_memory(self):
        action_type = (
            ActionTypeChoice.BUY if self.action_class == Buy else ActionTypeChoice.SALE
        )

        commission_rate_breakdown = (
            self.commission_calculator.get_commission_rate_breakdown(
                self.security,
                action_type,
                self.date,
            )
        )
        commission_amount_breakdown = (
            self.commission_calculator.get_commission_amount_breakdown_with_sign(
                self.security,
                action_type,
                self.date,
                total_traded_value=self.gross_value,
            )
        )
        commission_with_sign = float(sum(commission_amount_breakdown.values()))

        cashback_sign = math.copysign(1, commission_with_sign) * -1

        cashback_amount_with_sign = (
            int(
                abs(commission_amount_breakdown.get('brokers_commission_amount', 0))
                * self._get_cashback_rate()
            )
            * cashback_sign
        )

        trade = self.action_class(
            volume=self.volume,
            inoperative_price=self.price,
            total_value=self.gross_value
            + commission_with_sign
            + cashback_amount_with_sign,
            security=self.security,
            datetime=datetime.datetime.combine(
                date=self.date,
                time=(get_default_time_of_action_type(action_type)),
            ),
            portfolio=self.ddn_import_request.portfolio,
            tracing_number=self.ddn_import_request.uuid,
            broker=self.broker,
            csd_transaction_id=self.csd_transaction_id,
            cashback_amount=abs(cashback_amount_with_sign),
            **commission_amount_breakdown,
            **commission_rate_breakdown,
        )
        trade.set_actor(ActorChoice.DDN_IMPORTER)

        return trade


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
        portfolio = self.import_request.portfolio
        self.cashbacks = [
            cashback
            for cashback in Cashback.objects.filter(
                portfolio=self.import_request.portfolio,
            )
        ]
        self.broker_cache = _BrokerCache(portfolio=portfolio)
        self.security_resolver = _CSDSecurityResolver()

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

    def _create_row_instance(self, row, row_number):
        return _TradeRow(
            **row,
            ddn_import_request=self.import_request,
            security_resolver=self.security_resolver,
            broker_cache=self.broker_cache,
            cashbacks=self.cashbacks,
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
