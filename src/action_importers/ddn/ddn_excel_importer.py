import datetime
import logging
from functools import cache
from typing import Type, Dict, List

from django.db import transaction
from django.db.models import Q
from jdatetime import datetime as jdatetime
from openpyxl import load_workbook

from action_importers.ddn.exceptions import (
    DDNRowErrorWrapper,
    DDNRowError,
    DDNRowSecurityError,
    DDNTemplateError,
    DDNRowCellTypeError,
    DDNRowDateStrError,
    DDNRowTradeTypeError,
    DDNImportRequest,
)
from action_importers.ddn.models import SecuritySymbolAlias
from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.models import ActorChoice
from actions.sales.models import Sale
from actions.utils import get_default_time_of_action_type
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from core.utils.persian import str_permutations
from securities.exceptions import CommissionDoesNotExists
from securities.models import SecurityWithTradeMarket
from securities.models.security import OPTION_TYPES
from securities.tasks.security_aggregation_tasks import update_security_aggregation_task

logger = logging.getLogger('django')


class _SecurityCache:
    FARABOURSE_SYMBOL_FIRST_CHAR = 'ذ'

    def __init__(self, symbols: set[str], symbol_12chars: set[str]):
        self.preloaded_security_map = self._preload_relevant_securities(
            symbols, symbol_12chars
        )
        self._commission_cache = CommissionCalculatorWithCache()

    def _preload_relevant_securities(
        self, symbols: set[str], symbol_12chars: set[str]
    ) -> Dict:
        normalized_symbols = set()
        for symbol in symbols:
            normalized_symbols = normalized_symbols.union(
                self.all_possible_normalized_symbol(symbol=symbol)
            )

        symbols_or_symbol_12chars = normalized_symbols.union(symbol_12chars)

        securities = SecurityWithTradeMarket.objects.filter(
            Q(symbol_12chars__in=symbols_or_symbol_12chars)
            | Q(symbol__in=symbols_or_symbol_12chars)
            | Q(
                symbol__in=[
                    symbol.lstrip(self.FARABOURSE_SYMBOL_FIRST_CHAR)
                    for symbol in symbols_or_symbol_12chars
                ]
            )
        )

        securities_dict = {}
        for security in securities:
            if security.symbol_12chars:
                securities_dict[security.symbol_12chars] = security
            securities_dict[security.symbol] = security
        return securities_dict

    def get_commission(
        self,
        security_with_market,
        action_type,
        date,
        trade_value,
        today_trade_value_before_this_trade,
    ):
        try:
            return self._commission_cache.get_commission_amount_with_sign(
                security_with_market,
                action_type,
                date,
                trade_value=trade_value,
                today_trade_value_before_this_trade=today_trade_value_before_this_trade,
            )
        except CommissionDoesNotExists as e:
            logger.error(e, exc_info=True, extra={'combination': e.combination})
            commission_rate = DEFAULT_COMMISSIONS.get(
                security_with_market.security_type, DEFAULT_COMMISSIONS['default']
            )
            return (
                trade_value
                * commission_rate.get(action_type, 0)
                * (-1 if action_type == ActionTypeChoice.SALE else 1)
            )

    def get_security(self, symbol_or_symbol_12chars) -> SecurityWithTradeMarket | None:
        all_possible_symbols = self.all_possible_normalized_symbol(
            symbol=symbol_or_symbol_12chars
        )

        for possible_symbol in all_possible_symbols:
            security = self.preloaded_security_map.get(possible_symbol)
            if security:
                return security

            if possible_symbol.startswith(self.FARABOURSE_SYMBOL_FIRST_CHAR):
                stripped_symbol = self._remove_farabourse_symbol_first_char(
                    possible_symbol
                )
                security = self.preloaded_security_map.get(stripped_symbol)
                if security:
                    return security

        return None

    def _remove_farabourse_symbol_first_char(self, symbol):
        if symbol.startswith(self.FARABOURSE_SYMBOL_FIRST_CHAR):
            return symbol.lstrip(self.FARABOURSE_SYMBOL_FIRST_CHAR)
        return symbol

    def _replace_half_space_with(self, target_char: str, symbol: str):
        return symbol.replace('\u200c', target_char).replace('\u200f', target_char)

    def _lookup_special_cases(self, symbol):
        for obj in SecuritySymbolAlias.objects.all():
            symbol = symbol.replace(obj.text_to_replace, obj.replaced_text)
        return symbol

    def all_possible_normalized_symbol(self, symbol: str) -> set[str]:
        base_permutations = str_permutations(symbol)
        space_permutations = {
            self._replace_half_space_with(' ', perm) for perm in base_permutations
        }
        no_space_permutations = {
            self._replace_half_space_with('', perm) for perm in base_permutations
        }
        all_permutations = set(base_permutations).union(
            space_permutations, no_space_permutations
        )
        to_ret = set()
        for symbol in all_permutations:
            to_ret.add(self._lookup_special_cases(symbol))
        return to_ret

    def get_all_securities(self) -> List[SecurityWithTradeMarket]:
        return list(self.preloaded_security_map.values())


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
            raise DDNRowSecurityError(security_symbol, security_symbol_12chars)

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
            raise DDNRowDateStrError()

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


class DDNExcelImporter:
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

    def __init__(self, ddn_import_request: DDNImportRequest):
        self.exceptions = []
        self.ddn_import_request = ddn_import_request
        self.security_cache: _SecurityCache | None = None
        self._prepare_security_cache()

    @cache
    def _convert_file_to_json(self):
        necessary_titles = [
            'security_symbol',
            'security_symbol_12chars',
            'date_str',
            'buy_volume',
            'sale_volume',
            'buy_average_price',
            'sale_average_price',
        ]

        excel_file = self.ddn_import_request.import_file
        workbook = load_workbook(excel_file)
        sheet = workbook[workbook.sheetnames[0]]
        data = []
        self._validate_excel_template(sheet=sheet)
        if self.exceptions:
            return []
        row_counter = 1
        headers = list(self.columns_info.keys())
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if self._is_row_empty(row):
                continue
            row_data = {}
            for header, cell_value in zip(headers, row):
                if header not in necessary_titles:
                    continue
                try:
                    row_data[header] = self._cast_cell_value_to_expected_type(
                        cell_value, header
                    )
                except DDNRowCellTypeError as e:
                    self.exceptions.append(DDNRowErrorWrapper(e, row_counter))
            data.append(row_data)
            row_counter += 1
        return data

    def _cast_cell_value_to_expected_type(self, cell_value, header):
        expected_type = self.columns_info.get(header)['type']
        try:
            return expected_type(cell_value) if cell_value is not None else ''
        except (ValueError, TypeError):
            raise DDNRowCellTypeError(expected_type, type(cell_value), header)

    def _is_row_empty(self, row: tuple[str]) -> bool:
        return all(cell is None or not cell.strip() for cell in row)

    def _validate_excel_template(self, sheet):
        expected_column_titles = list(
            col['title'] for col in self.columns_info.values()
        )

        for col in range(1, len(expected_column_titles) + 1):
            if sheet.cell(row=1, column=col).value != expected_column_titles[col - 1]:
                self.exceptions.append(
                    DDNTemplateError(
                        expected_column_titles[col - 1],
                        sheet.cell(row=1, column=col).value,
                    )
                )

    def _update_securities_aggregation(self, security_cache: _SecurityCache):
        securities = security_cache.get_all_securities()
        for security in securities:
            update_security_aggregation_task.delay(
                self.ddn_import_request.portfolio.id, security.id
            )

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

    def create_all_trades(self) -> list:
        json_records = self._convert_file_to_json()
        row_counter = 1
        trade_rows = []
        for row in json_records:
            try:
                trade_row = _TradeRow(
                    **row,
                    ddn_import_request=self.ddn_import_request,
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

            except DDNRowError as e:
                self.exceptions.append(
                    DDNRowErrorWrapper(ddn_exception=e, row_number=row_counter)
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
