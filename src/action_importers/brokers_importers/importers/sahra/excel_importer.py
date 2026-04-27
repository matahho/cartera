import re
import datetime
from enum import Enum
from typing import Set, List, Type
from django.db import transaction, IntegrityError
from django.utils import timezone
from jdatetime import datetime as jdatetime
from psycopg2 import errors
from action_importers.brokers_importers.models import (
    BrokerTradeImportRequest,
)
from action_importers.brokers_importers.models.sahra import (
    SahraSecurityMap,
)
from action_importers.base_excel_importer import BaseExcelImporter
from action_importers.exceptions import (
    ImporterRowDateStrError,
    ImporterRowError,
    ImporterRowErrorWrapper,
    ImporterRowSecurityError,
)
from action_importers.brokers_importers.importers.sahra.exceptions import (
    SahraRowDescriptionError,
    SahraRowTotalValueError,
)
from action_importers.ddn.exceptions import (
    DDNRowTradeTypeError,
    DDNRowDuplicationWarning,
)
from actions.buys.models import Buy
from actions.models import BaseAction, ActionTypeChoice, ActorChoice
from actions.sales.models import Sale
from actions.utils import get_default_time_of_action_type
from xtra.ttl_cache import ttl_cache


class TradePersianEnum(Enum):
    BUY = 'خريد'
    SALE = 'فروش'


class _SahraTradeRow:
    SAHRA_DATE_STR_FORMAT = '%Y/%m/%d'
    DESCRIPTION_REGEX = re.compile(
        r'^(?P<action>خريد|فروش)\s+'
        r'(?P<volume>[\d,]+)\s+سهم\s+شرکت\s+'
        r'(?P<security>.+?)\s+متوسط\s+'
        r'(?P<price>[\d,]+)\s+ريال$'
    )

    def __init__(
        self,
        date_str: str,
        description: str,
        debtor: int,
        creditor: int,
        trade_import_request: BrokerTradeImportRequest,
        sahra_security_map_dict: dict,
    ):
        self.date = self._parse_date(date_str)
        self.description = description.strip()
        self.trade_import_request = trade_import_request
        self.portfolio = trade_import_request.portfolio
        self.broker_id = self.trade_import_request.broker_id
        self.sahra_security_map_dict = sahra_security_map_dict

        description_match = self.DESCRIPTION_REGEX.match(self.description)
        if not description_match:
            raise SahraRowDescriptionError()

        self.action_class = self._get_action_class(description_match)
        self.volume = self._get_volume(description_match)
        self.price = self._get_price(description_match)
        self.debtor = debtor
        self.creditor = creditor
        self.total_value = self._get_total_value()
        self.security_id = self._get_security_id(description_match)

    def _parse_date(self, date_str: str) -> datetime.date:
        try:
            return (
                jdatetime.strptime(date_str, self.SAHRA_DATE_STR_FORMAT)
                .togregorian()
                .date()
            )
        except (ValueError, TypeError):
            raise ImporterRowDateStrError()

    def _get_action_class(self, description_match: re.Match) -> Type[Buy | Sale]:
        action_str = description_match.group('action')
        if action_str == TradePersianEnum.BUY.value:
            return Buy
        if action_str == TradePersianEnum.SALE.value:
            return Sale
        raise DDNRowTradeTypeError()

    def _get_volume(self, description_match: re.Match) -> int:
        volume_str = description_match.group('volume')
        return self._parse_separated_int(volume_str)

    def _get_price(self, description_match: re.Match) -> int:
        price_str = description_match.group('price')
        return self._parse_separated_int(price_str)

    def _get_total_value(self) -> int:
        if self.action_class == Buy and self.debtor:
            return abs(self.debtor)
        elif self.action_class == Sale and self.creditor:
            return abs(self.creditor)

        raise SahraRowTotalValueError()

    def _get_security_id(self, description_match: re.Match) -> int:
        security_name_str = description_match.group('security')

        security_id = self.sahra_security_map_dict.get(security_name_str)
        if security_id:
            return security_id
        raise ImporterRowSecurityError(security_name_str)

    def _parse_separated_int(self, number_str: str) -> int:
        return int(number_str.replace(',', ''))

    def create_corresponding_action_in_memory(self):
        action_type = (
            ActionTypeChoice.BUY if self.action_class == Buy else ActionTypeChoice.SALE
        )

        trade = self.action_class(
            volume=self.volume,
            inoperative_price=self.price,
            total_value=self.total_value,
            datetime=datetime.datetime.combine(
                date=self.date,
                time=get_default_time_of_action_type(action_type),
            ),
            security_id=self.security_id,
            portfolio=self.portfolio,
            tracing_number=self.trade_import_request.uuid,
            broker_id=self.broker_id,
        )

        trade.set_actor(ActorChoice.SAHRA_IMPORTER)
        return trade


class SahraTradeExcelImporter(BaseExcelImporter):
    columns_info = {
        'date_str': {'title': 'تاریخ', 'type': str},
        'description': {'title': 'شرح', 'type': str},
        'debtor': {'title': 'بدهکار', 'type': int},
        'creditor': {'title': 'بستانکار', 'type': int},
        'remaining_balance': {'title': 'مانده', 'type': int},
        'broker_branch': {'title': 'شعبه', 'type': str},
    }

    def _get_necessary_titles(self) -> Set[str]:
        return {
            'date_str',
            'description',
            'debtor',
            'creditor',
        }

    @ttl_cache(ttl_in_seconds=10 * 60)
    def get_sahra_security_map_dict(self):
        to_return_map = {}
        for alias in SahraSecurityMap.objects.all():
            to_return_map[alias.security_name] = alias.security_id
        return to_return_map

    def _prepare_security_resolver(self):
        pass

    def _prepare_broker_cache(self):
        pass

    def create_all_actions(self) -> List[BaseAction]:
        json_records = self._convert_file_to_json()
        row_counter = 1
        trade_rows = []
        for row in json_records:
            try:
                trade_row = _SahraTradeRow(
                    **row,
                    trade_import_request=self.import_request,
                    sahra_security_map_dict=self.get_sahra_security_map_dict(),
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
