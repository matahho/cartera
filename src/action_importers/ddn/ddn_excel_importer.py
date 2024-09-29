import datetime
import logging
from typing import Type, Dict, List
import zoneinfo
from django.db import transaction
from django.db.models import Q
from actions.buys.models import Buy
from actions.sales.models import Sale
from openpyxl import load_workbook
from jdatetime import datetime as jdatetime
from actions.models import ActorChoice, ActionTypeChoice
from action_importers.ddn.exceptions import (
    DDNRowExceptionWrapper,
    DDNException,
    DDNSecurityError,
    DDNTemplateError,
    DDNCellTypeError,
    DDNDateStrError,
    DDNTradeTypeError,
    DDNImportRequest,
)
from core.utils.persian import str_permutations
from securities.models import Security
from securities.tasks.security_aggregation_tasks import update_security_aggregation_task
from securities.commission import get_commission_rate_with_sign

logger = logging.getLogger('django')


class _SecurityCache:
    FARABOURSE_SYMBOL_FIRST_CHAR = 'ذ'

    def __init__(self, symbols: set[str], symbol_12chars: set[str]):
        self.preloaded_securities = self._preload_relevant_securities(
            symbols, symbol_12chars
        )

    def _preload_relevant_securities(
        self, symbols: set[str], symbol_12chars: set[str]
    ) -> Dict:
        normalized_symbols = set()
        for symbol in symbols:
            normalized_symbols = normalized_symbols.union(
                self.all_possible_normalized_symbol(symbol=symbol)
            )

        symbols_or_symbol_12chars = normalized_symbols.union(symbol_12chars)

        securities = Security.objects.filter(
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

    def get_security(self, symbol_or_symbol_12chars) -> Security | None:
        all_possible_symbols = self.all_possible_normalized_symbol(
            symbol=symbol_or_symbol_12chars
        )

        # Try all possible normalized symbols
        for possible_symbol in all_possible_symbols:
            security = self.preloaded_securities.get(possible_symbol)
            if security:
                return security

            # Check if it starts with the FARABOURSE symbol prefix and remove it
            if possible_symbol.startswith(self.FARABOURSE_SYMBOL_FIRST_CHAR):
                stripped_symbol = self._remove_farabourse_symbol_first_char(
                    possible_symbol
                )
                security = self.preloaded_securities.get(stripped_symbol)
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
        special_cases = {
            'ضتن': 'ضتوان',
            'گکه 3س 01پ': 'سکه0312پ01',
            'گکه 2ب 02پ': 'سكه0211پ02',
            'گکه 4س 03پ': 'سكه0412پ03',
            'گکه 3د 04پ': 'سكه0310پ04',
            'گکه 4ب 05پ': 'سكه0411پ05',
            'غپاذر': 'غپآذر',
        }
        for key, value in special_cases.items():
            symbol = symbol.replace(key, value)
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
        all = set()
        for symbol in all_permutations:
            all.add(self._lookup_special_cases(symbol))
        return all

    def get_all_securities(self) -> List[Security]:
        return list(self.preloaded_securities.values())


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
        self.security_cache = security_cache
        self.ddn_import_request = ddn_import_request
        self.security = self.security_cache.get_security(
            security_symbol_12chars
        ) or self.security_cache.get_security(security_symbol)
        if not self.security:
            raise DDNSecurityError(security_symbol, security_symbol_12chars)

        self.date = self._parse_date(date_str=date_str)
        self.action_class = self._get_action_class(
            buy_volume, sale_volume, buy_average_price, sale_average_price
        )

    def _parse_date(self, date_str: str) -> datetime.date:
        try:
            return (
                jdatetime.strptime(date_str, self.DDN_DATE_STR_FORMAT)
                .togregorian()
                .date()
            )
        except (ValueError, TypeError):
            raise DDNDateStrError()

    def _get_action_class(
        self,
        buy_volume: int,
        sale_volume: int,
        buy_average_price: int,
        sale_average_price: int,
    ) -> Type[Buy | Sale]:
        if buy_volume and buy_average_price:
            self.volume = buy_volume
            self.price = buy_average_price
            return Buy
        elif sale_volume and sale_average_price:
            self.volume = sale_volume
            self.price = sale_average_price
            return Sale
        else:
            raise DDNTradeTypeError()

    def create_corresponding_action_in_memory(self):
        action_type = self.Action_type_mapping.get(self.action_class)
        commission_rate_with_sign = get_commission_rate_with_sign(
            self.security, action_type, self.date
        )

        trade = self.action_class(
            volume=self.volume,
            inoperative_price=self.price,
            total_value=self.price * self.volume * (1 - commission_rate_with_sign),
            security=self.security,
            datetime=datetime.datetime.combine(
                date=self.date,
                time=datetime.time(8, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran'))
                if self.action_class == Buy
                else datetime.time(12, 0, 0, tzinfo=zoneinfo.ZoneInfo('Asia/Tehran')),
            ),
            portfolio=self.ddn_import_request.portfolio,
            tracing_number=self.ddn_import_request.uuid,
        )
        trade.set_actor(ActorChoice.DDN_IMPORTER)

        return trade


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
            row_data = {}
            for header, cell_value in zip(headers, row):
                if header not in necessary_titles:
                    continue
                try:
                    row_data[header] = self._cast_cell_value_to_expected_type(
                        cell_value, header
                    )
                except DDNCellTypeError as e:
                    self.exceptions.append(DDNRowExceptionWrapper(e, row_counter))
            data.append(row_data)
            row_counter += 1
        return data

    def _cast_cell_value_to_expected_type(self, cell_value, header):
        expected_type = self.columns_info.get(header)['type']
        try:
            return expected_type(cell_value)
        except (ValueError, TypeError):
            raise DDNCellTypeError(expected_type, type(cell_value))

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

    def create_all_trades(self) -> bool:
        json_records = self._convert_file_to_json()
        symbols = set(record.get('security_symbol') for record in json_records)
        symbol_12chars = set(
            record.get('security_symbol_12chars') for record in json_records
        )
        security_cache = _SecurityCache(symbols=symbols, symbol_12chars=symbol_12chars)
        row_counter = 1
        trades = []
        for row in json_records:
            try:
                trades.append(
                    _TradeRow(
                        **row,
                        ddn_import_request=self.ddn_import_request,
                        security_cache=security_cache
                    ).create_corresponding_action_in_memory()
                )
            except DDNException as e:
                self.exceptions.append(
                    DDNRowExceptionWrapper(ddn_exception=e, row_number=row_counter)
                )
            row_counter += 1

        if self.exceptions:
            return False
        with transaction.atomic():
            for trade in trades:
                trade.save()
        self._update_securities_aggregation(security_cache=security_cache)
        return True
