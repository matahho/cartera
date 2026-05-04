import logging
from functools import cache
from typing import Dict
from typing import Set, List

from django.db import models
from django.db import transaction
from django.db.models import Q
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from openpyxl import load_workbook

from action_importers.ddn.models import SecuritySymbolAlias
from action_importers.exceptions import (
    ImporterRowErrorWrapper,
    ImporterRowError,
)
from action_importers.exceptions import (
    ImporterTemplateError,
    ImporterRowCellTypeError,
)
from action_importers.utils import replace_half_space_with
from actions.models import BaseAction
from brokers.models import Broker
from core.utils.persian import str_permutations
from portfolios.preferences_utils import get_portfolio_preferences
from securities.models import SecurityWithTradeMarket

logger = logging.getLogger('django')


class DaraSecurityTypeChoices(models.TextChoices):
    BONUS_SHARE = ('bonus_share', _('Bonus Share'))
    SECURITY = ('security', _('Security'))
    FARABOURSE_ETF = ('farabourse_etf', _('Farabourse_ETF'))


class _CSDSecurityResolver:
    FARABOURSE_SYMBOL_FIRST_CHAR = 'ذ'
    BONUS_SHARE_SYMBOL_LAST_CHAR = 'ج'
    FARABOURSE_ETF_SYMBOL_FIRST_CHARS = 'ذژ'

    def __init__(self, symbols: set[str], symbol_12chars: set[str]):
        self.preloaded_security_map = self._preload_relevant_securities(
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

        securities = SecurityWithTradeMarket.prefetched_markets_objects.filter(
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

    def _lookup_special_cases(self, symbol):
        for obj in SecuritySymbolAlias.objects.all():
            symbol = symbol.replace(obj.text_to_replace, obj.replaced_text)
        return symbol

    def all_possible_normalized_symbol(self, symbol: str) -> set[str]:
        base_permutations = str_permutations(symbol)
        space_permutations = {
            replace_half_space_with(' ', perm) for perm in base_permutations
        }
        no_space_permutations = {
            replace_half_space_with('', perm) for perm in base_permutations
        }
        all_permutations = set(base_permutations).union(
            space_permutations, no_space_permutations
        )
        to_ret = set()
        for symbol in all_permutations:
            to_ret.add(self._lookup_special_cases(symbol))
        return to_ret


class _BrokerCache:
    def __init__(self, portfolio):
        self._broker_map = self._preload_broker_map()
        self._portfolio = portfolio

    def _get_all_brokers(self) -> List[Broker]:
        return list(Broker.objects.all())

    def _preload_broker_map(self):
        self.brokers = self._get_all_brokers()

        broker_map = {}
        for broker in self.brokers:
            broker_map[broker.csd_code] = broker

        return broker_map

    def get_or_create_broker(self, broker_csd_code: str) -> Broker:
        if not broker_csd_code:
            return get_portfolio_preferences(
                portfolio=self._portfolio, date=timezone.now().date()
            ).default_broker
        founded_broker = self._broker_map.get(broker_csd_code)
        if not founded_broker:
            founded_broker = Broker.objects.create(csd_code=broker_csd_code)
            self._broker_map[broker_csd_code] = founded_broker
        return founded_broker


class BaseExcelImporter:
    columns_info: Dict[str, Dict[str, str]]

    def __init__(self, import_request):
        self.exceptions = []
        self.warnings = []
        self.import_request = import_request
        self.security_cache: _CSDSecurityResolver | None = None
        self._prepare_security_resolver()
        self.broker_cache: _BrokerCache | None = None
        self._prepare_broker_cache()

    def _prepare_security_resolver(self):
        raise NotImplementedError

    def _prepare_broker_cache(self):
        raise NotImplementedError

    def _create_row_instance(self, row, row_number):
        raise NotImplementedError

    def create_all_actions(self) -> List[BaseAction]:
        json_records = self._convert_file_to_json()
        row_counter = 1
        row_instances = []
        for row in json_records:
            if self._should_skip_json_record(row):
                continue
            try:
                row_instance = self._create_row_instance(row, row_counter)
                if row_instance:
                    row_instances.append((row_counter, row_instance))
            except ImporterRowError as e:
                self.exceptions.append(
                    ImporterRowErrorWrapper(
                        importer_exception=e, row_number=row_counter
                    )
                )

            row_counter += 1

        if self.exceptions:
            return []
        in_memory_actions = [
            (row_number, row_instance.create_corresponding_action_in_memory())
            for row_number, row_instance in row_instances
        ]
        saved_actions = []
        with transaction.atomic():
            for row_number, row_instance in in_memory_actions:
                created_action = self._save_action_for_row_instance(
                    row_instance, row_number
                )
                if created_action:
                    saved_actions.append(created_action)
        return saved_actions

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

    def _should_skip_json_record(self, row: dict[str, str]) -> bool:
        is_empty_row = all(
            cell_value is None
            or not (cell_value.strip() if type(cell_value) is str else cell_value)
            for cell_value in row.values()
        )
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

    def _save_action_for_row_instance(self, action, row_number):
        action.created = action.modified = timezone.now()
        action.save()
        return action
