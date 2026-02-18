import datetime
from dataclasses import dataclass, fields
from functools import cached_property

from actions.models import ActionTypeChoice
from commissions.commission_calculator import (
    CommissionCalculatorWithCache,
    DEFAULT_COMMISSIONS,
)
from securities.exceptions import CommissionDoesNotExists
from securities.models import SecurityWithTradeMarket, Security
from securities.price_v2 import Price


@dataclass
class KardexEntry:
    security: SecurityWithTradeMarket
    start_date: datetime.date
    end_date: datetime.date

    start_volume: int | None = None
    start_cost: int | None = None
    start_dps: int | None = None

    bought_volume: int | None = None
    bought_value: int | None = None

    sold_volume: int | None = None
    sold_value: int | None = None
    sold_cost: int | None = None

    sale_net_pnl: int | None = None

    bonus_shares: int | None = None
    received_stock_rights: int | None = None
    bought_stock_rights: int | None = None

    end_volume: int | None = None
    end_cost: int | None = None

    dps: int | None = None
    checked_out_dps: int | None = None

    @cached_property
    def start_gross_value(self):
        price = Price()
        return self.start_volume * (
            price.get_price_of_security_for_a_date(
                self.security.enigma_id, self.start_date
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

    @cached_property
    def start_net_value(self):
        commission_calc = CommissionCalculatorWithCache()
        try:
            commission_rate = commission_calc.get_commission_absolute_rate(
                self.security,
                ActionTypeChoice.SALE,
                self.start_date,
            )
        except CommissionDoesNotExists:
            commission_rate = DEFAULT_COMMISSIONS.get(
                self.security,
                DEFAULT_COMMISSIONS['default'],
            )[ActionTypeChoice.SALE]
        return self.start_gross_value * (1 - commission_rate)

    @cached_property
    def end_gross_value(self):
        price = Price()
        return self.end_volume * (
            price.get_price_of_security_for_a_date(
                self.security.enigma_id, self.end_date
            )
            or Security.SECURITY_NOMINAL_PRICE
        )

    @cached_property
    def end_net_value(self):
        commission_calc = CommissionCalculatorWithCache()
        try:
            commission_rate = commission_calc.get_commission_absolute_rate(
                self.security,
                ActionTypeChoice.SALE,
                self.end_date,
            )
        except CommissionDoesNotExists:
            commission_rate = DEFAULT_COMMISSIONS.get(
                self.security,
                DEFAULT_COMMISSIONS['default'],
            )[ActionTypeChoice.SALE]
        return self.end_gross_value * (1 - commission_rate)

    @property
    def end_break_even_price(self):
        if self.end_volume != 0:
            return self.end_net_value / self.end_volume
        return 0

    @property
    def realized_pnl(self):
        return self.sold_value - self.sold_cost + self.dps

    @property
    def unrealized_pnl(self):
        return self.end_net_value - self.end_cost

    @property
    def total_pnl(self):
        return self.realized_pnl + self.unrealized_pnl

    @property
    def not_checked_out_dps(self):
        return self.dps - self.checked_out_dps

    def validate(self):
        missing = [f.name for f in fields(self) if getattr(self, f.name) is None]

        if missing:
            raise ValueError(f"These fields are still None: {', '.join(missing)}")

        return self
