import datetime
import re
from enum import Enum
from typing import Set, Type

from jdatetime import datetime as jdatetime

from action_importers.base_excel_importer import BaseExcelImporter
from action_importers.brokers_importers.importers.sahra.exceptions import (
    SahraRowDescriptionError,
    SahraRowTotalValueError,
    SahraImporterRowDateStrError,
)
from action_importers.brokers_importers.models import (
    BrokerTradeImportRequest,
)
from action_importers.brokers_importers.models.sahra import (
    SahraSecurityMap,
)
from action_importers.ddn.exceptions import (
    DDNRowTradeTypeError,
)
from action_importers.exceptions import (
    ImporterRowSecurityError,
    ImporterRowErrorWrapper,
)
from actions.buys.models import Buy
from actions.models import ActionTypeChoice, ActorChoice
from actions.sales.models import Sale
from actions.utils import get_default_time_of_action_type
from core.utils.persian import normalize_str
from securities.repository import SecurityRepository

SAHRA_SUM_ROW_DESCRIPTION_TOKEN = 'جمع:'
SAHRA_RESIDUE_DESCRIPTION_TOKEN = 'نقل از قبل'
SAHRA_ETF_DESCRIPTION_TOKEN = 'صندوق با درآمد ثابت'
SAHRA_STOCK_DESCRIPTION_TOKEN = 'سهم'
SAHRA_COMPANY_DESCRIPTION_TOKEN = 'شرکت'


class TradePersianEnum(Enum):
    BUY = 'خريد'
    SALE = 'فروش'


class _SahraTradeRow:
    SAHRA_DATE_STR_FORMAT = '%Y/%m/%d'
    DESCRIPTION_REGEX = re.compile(
        r'^(?P<action>خريد|فروش)\s+'
        r'(?P<volume>[\d,]+)\s+'
        r'(واحد\s+)?'
        r'(?P<security>.+?)\s+'
        r'(متوسط\s+)?'
        r'(?P<price>[\d,]+)\s+'
        r'ريال$'
    )

    def __init__(
        self,
        date_str: str,
        description: str,
        debtor: int,
        creditor: int,
        trade_import_request: BrokerTradeImportRequest,
        sahra_security_map_dict: dict,
        security_name_map_dict: dict,
    ):
        self.date = self._parse_date(date_str)
        self.description = description.strip()
        self.trade_import_request = trade_import_request
        self.portfolio = trade_import_request.portfolio
        self.broker_id = self.trade_import_request.broker_id
        self.sahra_security_map_dict = sahra_security_map_dict
        self.security_name_map_dict = security_name_map_dict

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
            raise SahraImporterRowDateStrError()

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
        security_name_str_before_normalization = description_match.group(
            'security'
        ).strip()
        security_name_str_after_normalization = self._normalize_security_name_str(
            security_name_str_before_normalization
        )
        security = self.security_name_map_dict.get(
            security_name_str_after_normalization,
            self.sahra_security_map_dict.get(security_name_str_before_normalization),
        )
        if security:
            return security.id
        raise ImporterRowSecurityError(f'({security_name_str_before_normalization})')

    def _normalize_security_name_str(self, security_name_str: str) -> str:
        security_name_str = normalize_str(security_name_str)
        security_name_str = (
            security_name_str.replace(SAHRA_ETF_DESCRIPTION_TOKEN, '')
            .replace(SAHRA_COMPANY_DESCRIPTION_TOKEN, '')
            .replace(SAHRA_STOCK_DESCRIPTION_TOKEN, '')
            .strip()
        )
        return security_name_str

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

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.sahra_security_map_dict = self._get_sahra_security_map_dict()
        self.security_name_map_dict = (
            SecurityRepository().get_security_cache_map_by_name()
        )

    def _get_necessary_titles(self) -> Set[str]:
        return {
            'date_str',
            'description',
            'debtor',
            'creditor',
        }

    def _get_sahra_security_map_dict(self):
        to_return_map = {}
        for alias in SahraSecurityMap.objects.all():
            to_return_map[alias.security_name] = alias.security
        return to_return_map

    def _should_skip_json_record(self, json_record: dict[str, str]) -> bool:
        should_skip = super()._should_skip_json_record(json_record)

        for cell_header, cell_value in json_record.items():
            if cell_value and SAHRA_SUM_ROW_DESCRIPTION_TOKEN in str(cell_value):
                return True
            if cell_value and SAHRA_RESIDUE_DESCRIPTION_TOKEN in str(cell_value):
                return True
        return should_skip

    def _create_row_instance(self, row, row_number):
        try:
            return _SahraTradeRow(
                **row,
                trade_import_request=self.import_request,
                sahra_security_map_dict=self.sahra_security_map_dict,
                security_name_map_dict=self.security_name_map_dict,
            )
        except SahraRowDescriptionError as e:
            self.warnings.append(
                ImporterRowErrorWrapper(importer_exception=e, row_number=row_number)
            )
            return None
