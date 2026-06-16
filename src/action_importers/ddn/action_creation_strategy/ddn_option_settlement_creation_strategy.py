import datetime
import decimal
from dataclasses import dataclass

from django.db import models

from action_importers.ddn.action_creation_strategy.ddn_base_action_creation_strategy import (
    DDNBaseActionCreationStrategy,
)
from action_importers.ddn.exceptions import DDNRowTradeTypeError
from actions.models import ActionTypeChoice
from actions.option_settlements.models import OptionSettlement
from actions.utils import get_default_time_of_action_type
from securities.models.option_details import OptionTypeChoices
from securities.price_v2 import Price


class SettlementTypeChoices(models.TextChoices):
    PHYSICAL_CALL = 'physical_call', 'Physical Call'
    PHYSICAL_PUT = 'physical_put', 'Physical Put'
    DEFAULTED_CALL = 'defaulted_call', 'Defaulted Call'
    PHYSICAL_INSURER_PUT = 'physical_insurer_put', 'Physical Insurer Put'


@dataclass
class _OptionSettlementDataExtractor:
    option_type: OptionTypeChoices
    strike_price_attr: str
    physical_volume_attr: str | None
    defaulted_volume_attr: str | None
    persian_replacement_character: str
    settlement_type_choice: SettlementTypeChoices
    SETTLEMENT_COMMISSION_RATE = decimal.Decimal('0.0005')
    DEFAULT_PENALTY_RATE = decimal.Decimal('0.01')

    def from_row(self, row):
        option_detail = row.security.option_detail
        physical_settlement_volume = (
            getattr(row, self.physical_volume_attr) if self.physical_volume_attr else 0
        )
        defaulted_volume = (
            getattr(row, self.defaulted_volume_attr)
            if self.defaulted_volume_attr
            else 0
        )
        strike_price = getattr(row, self.strike_price_attr)
        return dict(
            security=row.security,
            portfolio=row.ddn_import_request.portfolio,
            underlying_asset=option_detail.underlying_asset,
            underlying_asset_price=Price().get_price_of_security_for_a_date(
                option_detail.underlying_asset.enigma_id, row.date
            ),
            cash_settlement_volume=0,
            dismissed_volume=0,
            datetime=datetime.datetime.combine(
                date=row.date,
                time=get_default_time_of_action_type(
                    ActionTypeChoice.OPTION_SETTLEMENT
                ),
            ),
            tracing_number=row.ddn_import_request.uuid,
            csd_transaction_id=row.csd_transaction_id,
            physical_settlement_volume=physical_settlement_volume,
            defaulted_volume=defaulted_volume,
            strike_price=strike_price,
            option_type=self.option_type,
            settlement_commission_amount=physical_settlement_volume
            * strike_price
            * option_detail.contract_size
            * self.SETTLEMENT_COMMISSION_RATE
            * -1,
            settlement_commission_rate=self.SETTLEMENT_COMMISSION_RATE,
            defaulted_penalty_amount=defaulted_volume
            * strike_price
            * option_detail.contract_size
            * self.DEFAULT_PENALTY_RATE
            * -1,
            defaulted_penalty_rate=self.DEFAULT_PENALTY_RATE,
            contract_size=option_detail.contract_size,
        )


OPTION_SETTLEMENT_CHARACTER_PARAMS = {
    'C': _OptionSettlementDataExtractor(
        option_type=OptionTypeChoices.CALL,
        strike_price_attr='buy_average_price',
        physical_volume_attr='buy_volume',
        defaulted_volume_attr=None,
        persian_replacement_character='ض',
        settlement_type_choice=SettlementTypeChoices.PHYSICAL_CALL,
    ),
    'P': _OptionSettlementDataExtractor(
        option_type=OptionTypeChoices.PUT,
        strike_price_attr='buy_average_price',
        physical_volume_attr='buy_volume',
        defaulted_volume_attr=None,
        persian_replacement_character='ط',
        settlement_type_choice=SettlementTypeChoices.PHYSICAL_PUT,
    ),
    'R': _OptionSettlementDataExtractor(
        option_type=OptionTypeChoices.PUT,
        strike_price_attr='sale_average_price',
        physical_volume_attr='sale_volume',
        defaulted_volume_attr=None,
        persian_replacement_character='ه',
        settlement_type_choice=SettlementTypeChoices.PHYSICAL_INSURER_PUT,
    ),
    'D': _OptionSettlementDataExtractor(
        option_type=OptionTypeChoices.CALL,
        strike_price_attr='sale_average_price',
        physical_volume_attr=None,
        defaulted_volume_attr='sale_volume',
        persian_replacement_character='ض',
        settlement_type_choice=SettlementTypeChoices.DEFAULTED_CALL,
    ),
}


class OptionSettlementCreationStrategy(DDNBaseActionCreationStrategy):
    action_class = OptionSettlement

    def _extract_prefix(self) -> str:
        for symbol_char in self.row.security_symbol:
            if symbol_char in OPTION_SETTLEMENT_CHARACTER_PARAMS.keys():
                return symbol_char
        raise DDNRowTradeTypeError()

    def get_action_fields_kwargs(self):
        prefix = self._extract_prefix()
        settlement_data = OPTION_SETTLEMENT_CHARACTER_PARAMS.get(prefix).from_row(
            self.row
        )

        return dict(**settlement_data)
