import datetime
import logging
from typing import Type, List, Set

from django.db import transaction
from jdatetime import datetime as jdatetime

from action_importers.excel_importer import BaseExcelImporter, _SecurityCache
from action_importers.exceptions import (
    ImporterRowErrorWrapper,
    ImporterRowError,
    ImporterRowDateStrError,
    DDNRowTradeTypeError,
    ImporterRowSecurityError,
)
from action_importers.ddn.models import DDNImportRequest
from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.models import ActorChoice
from actions.sales.models import Sale
from actions.utils import get_default_time_of_action_type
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
        ddn_import_request: DDNImportRequest,
        security_cache: _SecurityCache,
    ):
        self.volume = None
        self.price = None
        self.gross_value = None
        self.security_cache = security_cache
        self.ddn_import_request = ddn_import_request
        self.security = self.security_cache.get_security(
            security_symbol_12chars
        ) or self.security_cache.get_security(security_symbol)
        if not self.security:
            raise ImporterRowSecurityError(security_symbol, security_symbol_12chars)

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
        self.today_trade_value_before_this_trade = None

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
        action_type = self.Action_type_mapping.get(self.action_class)
        commission_with_sign = self.security_cache.get_commission(
            self.security,
            action_type,
            self.date,
            trade_value=self.gross_value,
            today_trade_value_before_this_trade=self.today_trade_value_before_this_trade,
        )
        action_type = (
            ActionTypeChoice.BUY if self.action_class == Buy else ActionTypeChoice.SALE
        )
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
        )
        trade.set_actor(ActorChoice.DDN_IMPORTER)

        return trade

    def set_today_trade_value_before_this_trade(self, amount):
        self.today_trade_value_before_this_trade = amount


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
        'broker': {'title': 'کارگزار ناظر', 'type': str},
        'broker_code': {'title': 'کد کارگزار ناظر', 'type': str},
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
        }

    def _prepare_security_cache(self):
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
        self.security_cache = _SecurityCache(
            symbols=symbols, symbol_12chars=symbol_12chars
        )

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
                )
                trade_value_so_far = 0
                for item in trade_rows:
                    if (
                        item.security == trade_row.security
                        and item.date == trade_row.date
                        and item.action_class is trade_row.action_class
                    ):
                        trade_value_so_far += item.price * item.volume
                trade_row.set_today_trade_value_before_this_trade(trade_value_so_far)
                trade_rows.append(trade_row)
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
            trade_row.create_corresponding_action_in_memory()
            for trade_row in trade_rows
        ]
        with transaction.atomic():
            for trade in trades:
                trade.save()
        self._update_securities_aggregation(security_cache=self.security_cache)
        return trades
