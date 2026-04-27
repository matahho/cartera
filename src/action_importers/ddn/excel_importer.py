import datetime
import logging
from typing import Type, List, Set

from django.db import transaction, IntegrityError
from django.utils import timezone
from jdatetime import datetime as jdatetime
from psycopg2 import errors

from action_importers.base_excel_importer import (
    BaseExcelImporter,
    _CSDSecurityResolver,
    _BrokerCache,
)
from action_importers.exceptions import (
    ImporterRowErrorWrapper,
    ImporterRowError,
    ImporterRowDateStrError,
    ImporterRowSecurityError,
)
from action_importers.ddn.exceptions import (
    DDNRowTradeTypeError,
    DDNRowDuplicationWarning,
)
from action_importers.ddn.models import DDNImportRequest
from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.models import ActorChoice
from actions.sales.models import Sale
from actions.utils import get_default_time_of_action_type
from commissions.commission_calculator import CommissionCalculatorWithCache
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
        security_cache: _CSDSecurityResolver,
        broker_cache: _BrokerCache,
    ):
        self.commission_calculator = CommissionCalculatorWithCache()
        self.volume = None
        self.price = None
        self.gross_value = None
        self.security_cache = security_cache
        self.broker_cache = broker_cache
        self.ddn_import_request = ddn_import_request
        self.security, _ = self.security_cache.get_security(security_symbol_12chars)
        if not self.security:
            self.security, _ = self.security_cache.get_security(security_symbol)
        if not self.security:
            raise ImporterRowSecurityError(security_symbol, security_symbol_12chars)

        self.broker = self.broker_cache.get_or_create_broker(
            broker_csd_code=broker_csd_code
        )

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

        trade = self.action_class(
            volume=self.volume,
            inoperative_price=self.price,
            total_value=self.gross_value + commission_with_sign,
            security=self.security,
            datetime=datetime.datetime.combine(
                date=self.date,
                time=(get_default_time_of_action_type(action_type)),
            ),
            portfolio=self.ddn_import_request.portfolio,
            tracing_number=self.ddn_import_request.uuid,
            broker=self.broker,
            csd_transaction_id=self.csd_transaction_id,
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

    def _prepare_security_resolver(self):
        if self.security_cache:
            return
        json_records = self._convert_file_to_json()
        symbols = set(
            record.get('security_symbol')
            for record in json_records
            if record.get('security_symbol')
        )
        symbol_12chars = set(
            record.get('security_symbol_12chars')
            for record in json_records
            if record.get('security_symbol_12chars')
        )
        self.security_cache = _CSDSecurityResolver(
            symbols=symbols, symbol_12chars=symbol_12chars
        )

    def _prepare_broker_cache(self):
        portfolio = self.import_request.portfolio
        self.broker_cache = _BrokerCache(portfolio=portfolio)

    def create_all_actions(self) -> List[Buy | Sale]:
        json_records = self._convert_file_to_json()
        row_counter = 1
        trade_rows = []
        for row in json_records:
            try:
                trade_row = _TradeRow(
                    **row,
                    ddn_import_request=self.import_request,
                    security_cache=self.security_cache,
                    broker_cache=self.broker_cache,
                )
                trade_rows.append((row_counter, trade_row))
            except ImporterRowError as e:
                self.exceptions.append(
                    ImporterRowErrorWrapper(
                        importer_exception=e, row_number=row_counter
                    )
                )
            row_counter += 1

        if self.exceptions:
            return []
        trades = [
            (row_number, trade_row.create_corresponding_action_in_memory())
            for row_number, trade_row in trade_rows
        ]
        saved_trades = []
        with transaction.atomic():
            for row_number, trade in trades:
                try:
                    trade.created = trade.modified = timezone.now()
                    trade.save()
                    saved_trades.append(trade)
                except IntegrityError as e:
                    if isinstance(e.__cause__, errors.UniqueViolation):
                        warning = DDNRowDuplicationWarning(
                            csd_transaction_id=trade.csd_transaction_id,
                        )

                        self.warnings.append(
                            ImporterRowErrorWrapper(
                                importer_exception=warning, row_number=row_number
                            )
                        )
                    else:
                        raise e
        return saved_trades
