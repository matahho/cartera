import datetime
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
class _OptionSettlementPrefixParams:
    option_type: OptionTypeChoices
    strike_price_attr: str
    physical_volume_attr: str | None
    defaulted_volume_attr: str | None
    persian_replacement_character: str
    settlement_type_choice: SettlementTypeChoices

    def from_row(self, row):
        return dict(
            physical_settlement_volume=(
                getattr(row, self.physical_volume_attr)
                if self.physical_volume_attr
                else 0
            ),
            defaulted_volume=(
                getattr(row, self.defaulted_volume_attr)
                if self.defaulted_volume_attr
                else 0
            ),
            strike_price=getattr(row, self.strike_price_attr),
            option_type=self.option_type,
        )


OPTION_SETTLEMENT_CHARACTER_PARAMS = {
    'C': _OptionSettlementPrefixParams(
        option_type=OptionTypeChoices.CALL,
        strike_price_attr='buy_average_price',
        physical_volume_attr='buy_volume',
        defaulted_volume_attr=None,
        persian_replacement_character='ض',
        settlement_type_choice=SettlementTypeChoices.PHYSICAL_CALL,
    ),
    'P': _OptionSettlementPrefixParams(
        option_type=OptionTypeChoices.PUT,
        strike_price_attr='buy_average_price',
        physical_volume_attr='buy_volume',
        defaulted_volume_attr=None,
        persian_replacement_character='ط',
        settlement_type_choice=SettlementTypeChoices.PHYSICAL_PUT,
    ),
    'R': _OptionSettlementPrefixParams(
        option_type=OptionTypeChoices.PUT,
        strike_price_attr='sale_average_price',
        physical_volume_attr='sale_volume',
        defaulted_volume_attr=None,
        persian_replacement_character='ه',
        settlement_type_choice=SettlementTypeChoices.PHYSICAL_INSURER_PUT,
    ),
    'D': _OptionSettlementPrefixParams(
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
        option_detail = self.row.security.option_detail

        return dict(
            security=self.row.security,
            portfolio=self.row.ddn_import_request.portfolio,
            underlying_asset=option_detail.underlying_asset,
            underlying_asset_price=Price().get_price_of_security_for_a_date(
                option_detail.underlying_asset.enigma_id, self.row.date
            ),
            contract_size=option_detail.contract_size,
            cash_settlement_volume=0,
            dismissed_volume=0,
            datetime=datetime.datetime.combine(
                date=self.row.date,
                time=get_default_time_of_action_type(
                    ActionTypeChoice.OPTION_SETTLEMENT
                ),
            ),
            tracing_number=self.row.ddn_import_request.uuid,
            csd_transaction_id=self.row.csd_transaction_id,
            **settlement_data
        )
