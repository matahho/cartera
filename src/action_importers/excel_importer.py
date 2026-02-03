from typing import Dict, List, Set
from django.db.models import Q
import logging
from action_importers.ddn.models import SecuritySymbolAlias
from actions.models import ActionTypeChoice, BaseAction
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from core.utils.persian import str_permutations
from securities.exceptions import CommissionDoesNotExists
from securities.models import SecurityWithTradeMarket

from action_importers.exceptions import (
    ImporterRowErrorWrapper,
    ImporterTemplateError,
    ImporterRowCellTypeError,
)
from openpyxl import load_workbook
from functools import cache
from django.utils.translation import gettext_lazy as _
from django.db import models


logger = logging.getLogger('django')


class DaraSecurityTypeChoices(models.TextChoices):
    BONUS_SHARE = ('bonus_share', _('Bonus Share'))
    SECURITY = ('security', _('Security'))
    FARABOURSE_ETF = ('farabourse_etf', _('Farabourse_ETF'))


class _SecurityCache:
    FARABOURSE_SYMBOL_FIRST_CHAR = 'ذ'
    BONUS_SHARE_SYMBOL_LAST_CHAR = 'ج'
    FARABOURSE_ETF_SYMBOL_FIRST_CHARS = 'ذژ'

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
            | Q(
                symbol__in=[
                    symbol.lstrip(self.FARABOURSE_ETF_SYMBOL_FIRST_CHARS)
                    for symbol in symbols_or_symbol_12chars
                ]
            )
            | Q(
                symbol__in=[
                    symbol.rstrip(self.BONUS_SHARE_SYMBOL_LAST_CHAR)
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
    ):
        try:
            return self._commission_cache.get_commission_amount_with_sign(
                security_with_market,
                action_type,
                date,
                trade_value=trade_value,
            )
        except CommissionDoesNotExists:
            # logger.error(e)
            commission_rate = DEFAULT_COMMISSIONS.get(
                security_with_market.security_type, DEFAULT_COMMISSIONS['default']
            )
            return (
                trade_value
                * commission_rate.get(action_type, 0)
                * (-1 if action_type == ActionTypeChoice.SALE else 1)
            )

    def get_security(self, symbol_or_symbol_12chars) -> tuple:
        all_possible_symbols = self.all_possible_normalized_symbol(
            symbol=symbol_or_symbol_12chars
        )

        for possible_symbol in all_possible_symbols:
            security = self.preloaded_security_map.get(possible_symbol)
            if security:
                return security, DaraSecurityTypeChoices.SECURITY

            if possible_symbol.startswith(self.FARABOURSE_ETF_SYMBOL_FIRST_CHARS):
                stripped_symbol = self._remove_alternative_etf_symbol_first_chars(
                    possible_symbol
                )
                security = self.preloaded_security_map.get(stripped_symbol)
                if security:
                    return security, DaraSecurityTypeChoices.FARABOURSE_ETF

            if possible_symbol.startswith(self.FARABOURSE_SYMBOL_FIRST_CHAR):
                stripped_symbol = self._remove_farabourse_symbol_first_char(
                    possible_symbol
                )
                security = self.preloaded_security_map.get(stripped_symbol)
                if security:
                    return security, DaraSecurityTypeChoices.FARABOURSE_ETF

            if possible_symbol.endswith(self.BONUS_SHARE_SYMBOL_LAST_CHAR):
                stripped_symbol = self._remove_bonus_symbol_last_char(possible_symbol)
                security = self.preloaded_security_map.get(stripped_symbol)
                if security:
                    return security, DaraSecurityTypeChoices.BONUS_SHARE

        return None, None

    def _remove_bonus_symbol_last_char(self, symbol):
        if symbol.endswith(self.BONUS_SHARE_SYMBOL_LAST_CHAR):
            return symbol.rstrip(self.BONUS_SHARE_SYMBOL_LAST_CHAR)
        return symbol

    def _remove_farabourse_symbol_first_char(self, symbol):
        if symbol.startswith(self.FARABOURSE_SYMBOL_FIRST_CHAR):
            return symbol.lstrip(self.FARABOURSE_SYMBOL_FIRST_CHAR)
        return symbol

    def _remove_alternative_etf_symbol_first_chars(self, symbol):
        if symbol.startswith(self.FARABOURSE_ETF_SYMBOL_FIRST_CHARS):
            return symbol.lstrip(self.FARABOURSE_ETF_SYMBOL_FIRST_CHARS)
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


class BaseExcelImporter:
    columns_info: Dict[str, Dict[str, str]]

    def __init__(self, import_request):
        self.exceptions = []
        self.import_request = import_request
        self.security_cache: _SecurityCache | None = None
        self._prepare_security_cache()

    def _prepare_security_cache(self):
        raise NotImplementedError

    def create_all_actions(self) -> List[BaseAction]:
        raise NotImplementedError

    @cache
    def _convert_file_to_json(self):
        necessary_titles = self._get_necessary_titles()
        excel_file = self.import_request.import_file
        workbook = load_workbook(excel_file)
        sheet = workbook[workbook.sheetnames[0]]
        data = []
        self._validate_excel_template(sheet=sheet)
        if self.exceptions:
            return []
        row_counter = 1
        headers = list(self.columns_info.keys())
        for row in sheet.iter_rows(min_row=2, values_only=True):
            if self._should_skip_row(row):
                continue
            row_data = {}
            for header, cell_value in zip(headers, row):
                if header not in necessary_titles:
                    continue
                try:
                    row_data[header] = self._cast_cell_value_to_expected_type(
                        cell_value, header
                    )
                except ImporterRowCellTypeError as e:
                    self.exceptions.append(ImporterRowErrorWrapper(e, row_counter))
            data.append(row_data)
            row_counter += 1
        return data

    def _get_necessary_titles(self) -> Set[str]:
        raise NotImplementedError

    def _cast_cell_value_to_expected_type(self, cell_value, header):
        expected_type = self.columns_info.get(header)['type']
        try:
            if isinstance(cell_value, str) and expected_type == int:
                cell_value = cell_value.replace(',', '')
            return expected_type(cell_value) if cell_value is not None else ''
        except (ValueError, TypeError):
            raise ImporterRowCellTypeError(expected_type, type(cell_value), header)

    def _should_skip_row(self, row: tuple[str]) -> bool:
        is_empty_row = all(cell is None or not cell.strip() for cell in row)
        return is_empty_row

    def _validate_excel_template(self, sheet):
        expected_column_titles = list(
            col['title'] for col in self.columns_info.values()
        )
        for col in range(1, len(expected_column_titles) + 1):
            if sheet.cell(row=1, column=col).value != expected_column_titles[col - 1]:
                self.exceptions.append(
                    ImporterTemplateError(
                        expected_column_titles[col - 1],
                        sheet.cell(row=1, column=col).value,
                    )
                )
