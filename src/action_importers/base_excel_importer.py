import logging
from functools import cache
from typing import Dict
from typing import Set, List

from django.db import models
from django.db import transaction
from django.utils import timezone
from django.utils.translation import gettext_lazy as _
from openpyxl import load_workbook

from action_importers.ddn.action_creation_strategy.ddn_option_settlement_creation_strategy import (
    OPTION_SETTLEMENT_CHARACTER_PARAMS,
)
from action_importers.ddn.models import SecuritySymbolAlias
from action_importers.exceptions import (
    ImporterRowErrorWrapper,
    ImporterRowError,
    ImporterUnknownRowError,
    ImporterFailError,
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
from securities.repository import SecurityRepository

logger = logging.getLogger('django')


class DaraSecurityTypeChoices(models.TextChoices):
    BONUS_SHARE = ('bonus_share', _('Bonus Share'))
    SECURITY = ('security', _('Security'))
    FARABOURSE_ETF = ('farabourse_etf', _('Farabourse_ETF'))


class _CSDSecurityResolver:
    FARABOURSE_SYMBOL_FIRST_CHAR = 'ذ'
    BONUS_SHARE_SYMBOL_LAST_CHAR = 'ج'
    FARABOURSE_ETF_SYMBOL_FIRST_CHARS = 'ذژ'

    def __init__(self):
        securities_map_by_id = SecurityRepository().get_security_cache_map_by_id()
        securities_map_by_symbol = {
            security.symbol: security for security in securities_map_by_id.values()
        }
        securities_map_by_symbol_12chars = {
            security.symbol_12chars: security
            for security in securities_map_by_id.values()
            if security.symbol_12chars
        }
        securities_map_by_symbol.update(securities_map_by_symbol_12chars)
        self.preloaded_security_map = securities_map_by_symbol

    def get_security_by_symbol_12chars(self, symbol_12chars: str):
        security = self.preloaded_security_map.get(symbol_12chars)
        if security:
            return security, None
        return None, None

    def get_security_by_symbol(self, symbol) -> tuple:  # NoQA: C901
        normalized_symbols = self.all_possible_normalized_symbol(symbol=symbol)
        for possible_symbol in normalized_symbols:
            for candidate_symbol, dara_security_type in self._get_lookup_candidates(
                possible_symbol
            ):
                security = self.preloaded_security_map.get(candidate_symbol)
                if security:
                    return security, dara_security_type
        return None, None

    def _get_lookup_candidates(self, symbol):
        candidates = [
            (symbol, DaraSecurityTypeChoices.SECURITY),
            (
                self._remove_alternative_etf_symbol_first_chars(symbol),
                DaraSecurityTypeChoices.FARABOURSE_ETF,
            ),
            (
                self._remove_farabourse_symbol_first_char(symbol),
                DaraSecurityTypeChoices.FARABOURSE_ETF,
            ),
            (
                self._remove_bonus_symbol_last_char(symbol),
                DaraSecurityTypeChoices.BONUS_SHARE,
            ),
        ]

        deduplicated_candidates = []
        seen_symbols = set()
        for candidate_symbol, dara_security_type in candidates:
            if candidate_symbol in seen_symbols:
                continue
            seen_symbols.add(candidate_symbol)
            deduplicated_candidates.append((candidate_symbol, dara_security_type))
        return deduplicated_candidates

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
            space_permutations, no_space_permutations, {symbol}
        )
        option_settlement_permutations = set()
        for sym in all_permutations:
            option_settlement_permutations = option_settlement_permutations.union(
                {
                    sym.replace(
                        settlement_char,
                        settlement_data_class.persian_replacement_character,
                    )
                    for settlement_char, settlement_data_class in OPTION_SETTLEMENT_CHARACTER_PARAMS.items()
                }
            )
        all_permutations = all_permutations.union(option_settlement_permutations)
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

    def get_or_create_broker(
        self, broker_csd_code: str, broker_name: str | None = None
    ) -> Broker:
        if not broker_csd_code:
            return get_portfolio_preferences(
                portfolio=self._portfolio, date=timezone.now().date()
            ).default_broker
        founded_broker = self._broker_map.get(broker_csd_code)
        if not founded_broker:
            founded_broker = Broker.objects.create(
                csd_code=broker_csd_code,
                proposed_name=broker_name,
            )
            self._broker_map[broker_csd_code] = founded_broker
        return founded_broker


class BaseExcelImporter:
    columns_info: Dict[str, Dict[str, str]]

    def __init__(self, import_request):
        self.exceptions = []
        self.warnings = []
        self.import_request = import_request

    def _create_row_instance(self, row, row_number):
        raise NotImplementedError

    def create_all_actions(self) -> List[BaseAction]:  # NoQA: C901
        # TODO: simplify this if possible
        json_records = self._convert_file_to_json()
        row_counter = 1
        row_instances = []
        for row in json_records:
            if self._should_skip_json_record(row):
                continue
            try:
                action = self._create_row_instance(row, row_counter)
                if action:
                    row_instances.append((row_counter, action))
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
            for row_number, action in in_memory_actions:
                try:
                    created_action = self._save_in_memory_row_action(action, row_number)
                    if created_action:
                        saved_actions.append(created_action)
                except Exception as e:
                    logger.info(
                        f'Error saving row for request: {self.import_request.uuid} {row_number}: {e}'
                    )
                    self.exceptions.append(
                        ImporterRowErrorWrapper(
                            importer_exception=(
                                e
                                if isinstance(e, ImporterUnknownRowError)
                                else ImporterUnknownRowError()
                            ),
                            row_number=row_number,
                        )
                    )
        if self.exceptions:
            raise ImporterFailError

        return saved_actions

    @cache
    def _convert_file_to_json(self):
        necessary_titles = self._get_necessary_titles()
        data = []
        if self.exceptions:
            return []
        row_counter = 1
        headers = list(self.columns_info.keys())
        rows = self._validate_and_get_rows_from_excel_file()
        for row in rows:
            row_data = {}
            if self._should_skip_row(row):
                continue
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
        if self.exceptions:
            return []
        return data

    def _validate_and_get_rows_from_excel_file(self):
        excel_file = self.import_request.import_file
        workbook = load_workbook(excel_file)
        sheet = workbook[workbook.sheetnames[0]]
        self._validate_excel_template(sheet=sheet)
        return list(sheet.iter_rows(min_row=2, values_only=True))

    def _get_necessary_titles(self) -> Set[str]:
        raise NotImplementedError

    def _cast_cell_value_to_expected_type(self, cell_value, header):
        expected_type = self.columns_info.get(header)['type']
        try:
            if isinstance(cell_value, str) and expected_type == int:
                cell_value = cell_value.replace(',', '')
            return expected_type(cell_value) if cell_value is not None else ''
        except (ValueError, TypeError):
            raise ImporterRowCellTypeError(expected_type, header, cell_value)

    def _should_skip_json_record(self, json_record: dict[str, str]) -> bool:
        is_empty_record = all(
            val is None or not (val.strip() if type(val) is str else val)
            for val in json_record.values()
        )
        return is_empty_record

    def _should_skip_row(self, row: tuple[str]) -> bool:
        is_empty_row = all(
            cell_value is None
            or not (cell_value.strip() if type(cell_value) is str else cell_value)
            for cell_value in row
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

    def _save_in_memory_row_action(self, action, row_number):
        action.created = action.modified = timezone.now()
        action.save()
        return action
