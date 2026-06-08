import datetime
import math
from dataclasses import dataclass

from action_importers.ddn.action_creation_strategy.ddn_base_action_creation_strategy import (
    DDNBaseActionCreationStrategy,
)
from actions.buys.models import Buy
from actions.models import ActionTypeChoice
from actions.sales.models import Sale
from actions.utils import get_default_time_of_action_type
from commissions.cashbacks.repository import CashbackRepository
from commissions.commission_calculator import CommissionCalculatorWithCache
from securities.models.security import OPTION_TYPES


@dataclass
class _CommissionsAndCashbackData:
    commission_fields: dict
    commission_with_sign: int
    cashback_amount_with_sign: float


def _get_gross_value(volume, price, security):
    return (
        price * volume * security.option_detail.contract_size
        if security.security_type in OPTION_TYPES
        else price * volume
    )


def _get_commissions_and_cashback_data(
    security,
    action_type,
    date,
    gross_value,
    portfolio,
    broker,
) -> _CommissionsAndCashbackData:
    commission_calculator = CommissionCalculatorWithCache()

    commission_rate_breakdown = commission_calculator.get_commission_rate_breakdown(
        security, action_type, date
    )
    commission_amount_breakdown = (
        commission_calculator.get_commission_amount_breakdown_with_sign(
            security, action_type, date, total_traded_value=gross_value
        )
    )
    commission_with_sign = int(sum(commission_amount_breakdown.values()))

    cashback_instance = CashbackRepository().get_by_portfolio_broker_and_date(
        portfolio, broker, date
    )
    cashback_rate = cashback_instance.cashback_rate if cashback_instance else 0

    cashback_sign = math.copysign(1, commission_with_sign) * -1
    cashback_amount_with_sign = (
        int(
            abs(commission_amount_breakdown.get('brokers_commission_amount', 0))
            * cashback_rate
        )
        * cashback_sign
    )

    return _CommissionsAndCashbackData(
        commission_fields={**commission_rate_breakdown, **commission_amount_breakdown},
        commission_with_sign=commission_with_sign,
        cashback_amount_with_sign=cashback_amount_with_sign,
    )


def _get_trade_action_fields_kwargs(row, action_type, volume, price):
    gross_value = _get_gross_value(volume, price, row.security)
    commissions_and_cashback = _get_commissions_and_cashback_data(
        security=row.security,
        action_type=action_type,
        date=row.date,
        gross_value=gross_value,
        portfolio=row.ddn_import_request.portfolio,
        broker=row.broker,
    )
    return dict(
        volume=volume,
        inoperative_price=price,
        total_value=(
            gross_value
            + commissions_and_cashback.commission_with_sign
            + commissions_and_cashback.cashback_amount_with_sign
        ),
        cashback_amount=abs(commissions_and_cashback.cashback_amount_with_sign),
        security=row.security,
        broker=row.broker,
        csd_transaction_id=row.csd_transaction_id,
        datetime=datetime.datetime.combine(
            date=row.date,
            time=get_default_time_of_action_type(action_type),
        ),
        portfolio=row.ddn_import_request.portfolio,
        tracing_number=row.ddn_import_request.uuid,
        **commissions_and_cashback.commission_fields,
    )


class DDNBuyCreationStrategy(DDNBaseActionCreationStrategy):
    action_class = Buy

    def get_action_fields_kwargs(self) -> dict:
        return _get_trade_action_fields_kwargs(
            row=self.row,
            action_type=ActionTypeChoice.BUY,
            volume=self.row.buy_volume,
            price=self.row.buy_average_price,
        )


class DDNSaleCreationStrategy(DDNBaseActionCreationStrategy):
    action_class = Sale

    def get_action_fields_kwargs(self) -> dict:
        return _get_trade_action_fields_kwargs(
            row=self.row,
            action_type=ActionTypeChoice.SALE,
            volume=self.row.sale_volume,
            price=self.row.sale_average_price,
        )
